"""_diag_preflight.py - Auditoria unificada ANTES de ejecutar M y D.

Read-only. No modifica DB, no crea usuarios, no escribe en el proyecto.
Verifica TODO el trabajo pendiente (M + D + blindaje) en un solo pase.

Uso:
    python scripts/_diag_preflight.py
    python scripts/_diag_preflight.py --log docs/PREFLIGHT.md
"""
import os, sys, json, subprocess, argparse
from pathlib import Path
from collections import Counter

parser = argparse.ArgumentParser()
parser.add_argument("--log", default=None)
args, _ = parser.parse_known_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))

if "DJANGO_SETTINGS_MODULE" not in os.environ:
    for cand in ("django_retorica.settings.dev",
                 "django_retorica.settings.production",
                 "django_retorica.settings"):
        try:
            __import__(cand)
            os.environ["DJANGO_SETTINGS_MODULE"] = cand
            break
        except ImportError:
            continue

import django
django.setup()

from django.conf import settings
from django.apps import apps
from django.contrib import admin

OK, WARN, FAILS, INFO, TODO = [], [], [], [], []

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

def safe_get(name):
    try:
        return apps.get_model("core", name)
    except LookupError:
        return None

def run(cmd, cwd=None):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=10, cwd=cwd or str(ROOT))
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    except Exception as e:
        return -1, "", str(e)

# ═══════════════════════════════════════════════════════════════
header("A", "ENTORNO Y SETTINGS")
# ═══════════════════════════════════════════════════════════════
print(f"  SETTINGS_MODULE: {os.environ.get('DJANGO_SETTINGS_MODULE')}")
print(f"  DEBUG:           {settings.DEBUG}")
print(f"  USE_TZ:          {settings.USE_TZ}")
print(f"  DB engine:       {settings.DATABASES['default']['ENGINE']}")
print(f"  SECRET_KEY len:  {len(settings.SECRET_KEY)}")
OK.append("Entorno cargado")

# ═══════════════════════════════════════════════════════════════
header("B", "GIT Y REPO")
# ═══════════════════════════════════════════════════════════════
rc, out, err = run(["git", "status", "--short"])
if rc == 0:
    lines = [l for l in out.split("\n") if l.strip()]
    if not lines:
        print("  [OK] Working tree limpio")
        OK.append("git status: working tree limpio")
    else:
        print(f"  [WARN] {len(lines)} archivo(s) sin commitear:")
        for l in lines[:10]:
            print(f"    {l}")
        WARN.append(f"{len(lines)} archivos sin commitear")
else:
    print(f"  [WARN] git status fallo: {err[:80]}")
    WARN.append("git status no disponible")

rc, out, _ = run(["git", "log", "--oneline", "-5"])
if rc == 0 and out:
    print(f"\n  Ultimos 5 commits:")
    for l in out.split("\n"):
        print(f"    {l}")

gi = Path(".gitignore")
if gi.exists():
    gi_txt = gi.read_text(encoding="utf-8", errors="replace")
    checks = {
        "docs/plan_*.csv":   "docs/plan_*.csv" in gi_txt,
        "backups/":          "backups/" in gi_txt,
        "docs/DIAG_*.md":    "docs/DIAG_*.md" in gi_txt,
    }
    print(f"\n  .gitignore:")
    for pat, ok in checks.items():
        print(f"    {pat:<20} {'[OK]' if ok else '[MISS]'}")
    if not checks["docs/plan_*.csv"]:
        WARN.append(".gitignore sin docs/plan_*.csv")

# ═══════════════════════════════════════════════════════════════
header("C", "MODELOS SRS - los dos sistemas")
# ═══════════════════════════════════════════════════════════════
FC = safe_get("Flashcard")
RV = safe_get("Review")
PTL = safe_get("ProgresoTecnicaLectura")
TL = safe_get("TecnicaLectura")
EJ = safe_get("EjercicioLectura")
TX = safe_get("Texto")

sistemas = []
if FC and RV:
    n_fc = FC.objects.count()
    n_rv = RV.objects.count()
    print(f"  Legacy:    Flashcard={n_fc}  Review={n_rv}")
    sistemas.append(("legacy", n_fc, n_rv))

if PTL and TL:
    n_ptl = PTL.objects.count()
    n_tl = TL.objects.count()
    print(f"  Actual:    ProgresoTecnicaLectura={n_ptl}  TecnicaLectura={n_tl}")
    sistemas.append(("actual", n_ptl, n_tl))

if len(sistemas) == 2:
    WARN.append("Dos sistemas SRS coexisten (legacy + actual)")
    print(f"\n  [WARN] Coexisten 2 sistemas SRS. La vista real usa el 'actual'.")

# ═══════════════════════════════════════════════════════════════
header("D", "OPCION M - Flashcard")
# ═══════════════════════════════════════════════════════════════
if not FC:
    print("  [FAIL] Flashcard no existe")
    FAILS.append("Flashcard no existe")
else:
    fc_fields = [f.name for f in FC._meta.get_fields() if hasattr(f, "name")]
    tiene_tec = "tecnica" in fc_fields
    tiene_niv = "nivel_mcer" in fc_fields
    total = FC.objects.count()
    print(f"  tiene Flashcard.tecnica:    {tiene_tec}")
    print(f"  tiene Flashcard.nivel_mcer: {tiene_niv}")
    print(f"  Total flashcards:           {total}")

    if not tiene_tec or not tiene_niv:
        TODO.append("M: migracion Flashcard.tecnica + nivel_mcer (no aplicada)")

    # Backfillability
    if total:
        n_src = FC.objects.exclude(fuente_id__isnull=True).exclude(fuente_id=0).count()
        print(f"  fuente_id poblado: {n_src}/{total}")
        if n_src == 0:
            WARN.append(f"M: backfill automatico NO viable (fuente_id=0/{total})")

    # Admin
    ma = admin.site._registry.get(FC)
    if ma:
        lf = list(getattr(ma, "list_filter", ()) or ())
        ac = list(getattr(ma, "autocomplete_fields", ()) or ())
        print(f"  Admin.list_filter:         {lf}")
        print(f"  Admin.autocomplete_fields: {ac}")
        if "nivel_mcer" not in lf:
            TODO.append("M: anadir 'nivel_mcer' a FlashcardAdmin.list_filter")

# ═══════════════════════════════════════════════════════════════
header("E", "OPCION D - A1 (densificar a 2.00)")
# ═══════════════════════════════════════════════════════════════
if not TL or not EJ:
    print("  [FAIL] TecnicaLectura o EjercicioLectura no existen")
    FAILS.append("Modelos MCER no disponibles")
else:
    a1_ids = list(TL.objects.filter(nivel_mcer="A1").values_list("id", flat=True))
    ej_por_tec = Counter(EJ.objects.filter(tecnica_id__in=a1_ids).values_list("tecnica_id", flat=True))
    counts = [ej_por_tec.get(tid, 0) for tid in a1_ids]
    total_ej = sum(counts)
    ratio = total_ej / len(a1_ids) if a1_ids else 0
    faltan = len(a1_ids) * 2 - total_ej

    print(f"  Tecnicas A1:   {len(a1_ids)}")
    print(f"  Ejercicios A1: {total_ej}")
    print(f"  Ratio actual:  {ratio:.2f}")
    print(f"  Faltan:        {faltan}")

    if ratio >= 2.00:
        OK.append(f"D: A1 ya en {ratio:.2f}")
    else:
        TODO.append(f"D: densificar A1 (faltan {faltan} ejercicios)")

    # Tipos actuales
    tipos = Counter(EJ.objects.filter(tecnica_id__in=a1_ids).values_list("tipo", flat=True))
    print(f"  Tipos: {dict(tipos)}")

# ═══════════════════════════════════════════════════════════════
header("F", "SCHEMA EjercicioLectura + payload")
# ═══════════════════════════════════════════════════════════════
if EJ:
    print("  Campos del modelo:")
    for f in EJ._meta.get_fields():
        if hasattr(f, "name"):
            rel = getattr(f, "related_model", None)
            marca = f"  -> FK({rel.__name__})" if rel else ""
            print(f"    {f.name:<20} {type(f).__name__:<18}{marca}")

    # Payload schema real
    claves = Counter()
    for p in EJ.objects.values_list("payload", flat=True):
        if isinstance(p, dict):
            for k in p.keys():
                claves[k] += 1
    print(f"\n  Payload (claves en los 606 ejercicios):")
    for k, n in claves.most_common(10):
        print(f"    {k:<25} {n} ejercicios")

    # Ejemplo real
    ej = EJ.objects.filter(tecnica__nivel_mcer="A1").first()
    if ej:
        print(f"\n  Ejemplo id={ej.id}:")
        print(f"    tipo:      {ej.tipo}")
        print(f"    enunciado: {ej.enunciado[:80]}")
        print(f"    payload:   {json.dumps(ej.payload, ensure_ascii=False)[:120]}")
        OK.append("Payload schema identificado")

    # Texto en A1
    n_con_texto = EJ.objects.filter(tecnica__nivel_mcer="A1").exclude(texto__isnull=True).count()
    print(f"\n  A1 con texto_id:  {n_con_texto}")

# ═══════════════════════════════════════════════════════════════
header("G", "VIEWS - que modelo usa cada una")
# ═══════════════════════════════════════════════════════════════
views_check = [
    ("core/views_flashcards_sesion.py", ["ProgresoTecnicaLectura", "TecnicaLectura", "Flashcard"]),
    ("core/views_lectura.py", ["ProgresoTecnicaLectura", "TecnicaLectura", "Flashcard"]),
    ("core/views_estudiante.py", ["ProgresoTecnicaLectura", "Flashcard"]),
]
for path, modelos in views_check:
    p = Path(path)
    if not p.exists():
        continue
    txt = p.read_text(encoding="utf-8", errors="replace")
    usos = {m: txt.count(m) for m in modelos}
    print(f"  {path}:")
    for m, n in usos.items():
        print(f"    {m:<25} {n} usos")

# ═══════════════════════════════════════════════════════════════
header("H", "TESTS")
# ═══════════════════════════════════════════════════════════════
tests_dir = Path("core/tests")
if tests_dir.exists():
    test_files = sorted(tests_dir.glob("test_*.py"))
    print(f"  Archivos de tests: {len(test_files)}")
    for tf in test_files:
        print(f"    {tf.name}")
    if any("srs" in tf.name for tf in test_files):
        INFO.append("Tests SRS presentes (verificar tras cambios)")
else:
    WARN.append("core/tests/ no existe")

# ═══════════════════════════════════════════════════════════════
header("I", "PILOT TEST - secciones presentes")
# ═══════════════════════════════════════════════════════════════
pilot = Path("scripts/pilot_test.py")
if not pilot.exists():
    FAILS.append("pilot_test.py no existe")
    print("  [FAIL] no existe")
else:
    pt = pilot.read_text(encoding="utf-8", errors="replace")
    sec = {
        "[11] WARNINGS":         "[11] WARNINGS" in pt or "header(11," in pt,
        "[12] DASHBOARD_ESTUDIANTE": "[12] DASHBOARD_ESTUDIANTE" in pt,
        "[13] DENSIFICACION_A1":  "[13] DENSIFICACION_A1" in pt,
        "import re":              "import re" in pt,
    }
    print(f"  pilot_test.py ({len(pt)} bytes)")
    for name, ok in sec.items():
        print(f"    {name:<30} {'[OK]' if ok else '[MISS]'}")
        if not ok:
            if "13" in name:
                TODO.append("Blindaje: anadir [13] DENSIFICACION_A1 al pilot")
            elif name == "import re":
                FAILS.append("pilot_test.py no importa re (rompe secciones)")
    rc, _, _ = run([sys.executable, "-m", "py_compile", str(pilot)])
    if rc == 0:
        print(f"    {'compila':<30} [OK]")
    else:
        FAILS.append("pilot_test.py no compila")

# ═══════════════════════════════════════════════════════════════
header("J", "DOCS")
# ═══════════════════════════════════════════════════════════════
docs = Path("docs")
if docs.exists():
    for name in ("CIERRE_AUDITORIA_MCER.md", "DIAG_OPCION_M.md",
                 "DIAG_OPCION_D.md", "PREFLIGHT.md"):
        p = docs / name
        print(f"  {name:<35} {'[OK]' if p.exists() else '[MISS]'}")
else:
    WARN.append("docs/ no existe")

# ═══════════════════════════════════════════════════════════════
header("K", "SCRIPTS PREVIOS")
# ═══════════════════════════════════════════════════════════════
scripts_check = [
    "scripts/diag_all.py",
    "scripts/pilot_test.py",
    "scripts/_diag_opcion_m.py",
    "scripts/_diag_opcion_d.py",
    "scripts/_inspect_payload.py",
    "scripts/_plan_densificacion.py",
    "scripts/_flashcard_migration.py",
    "scripts/_seed_densificacion_a1.py",
    "scripts/_apply_opcion_m.py",
]
for path in scripts_check:
    p = Path(path)
    ok = p.exists()
    print(f"  {path:<40} {'[OK]' if ok else '[MISS]'}")
    if ok:
        rc, _, err = run([sys.executable, "-m", "py_compile", path])
        if rc != 0:
            FAILS.append(f"{path} no compila")

# ═══════════════════════════════════════════════════════════════
header("L", "ARCHIVOS GENERADOS (CSVs)")
# ═══════════════════════════════════════════════════════════════
for name in ("docs/plan_densificacion_A1.csv",
             "docs/plan_densificacion_A1_full.csv",
             "docs/plan_flashcards.csv",
             "docs/plan_backfill_flashcards.csv"):
    p = Path(name)
    if p.exists():
        print(f"  {name:<40} {p.stat().st_size} bytes")
    else:
        print(f"  {name:<40} (no existe)")

# ═══════════════════════════════════════════════════════════════
header("M", "VEREDICTO Y PLAN DE EJECUCION")
# ═══════════════════════════════════════════════════════════════
print(f"\n  OK:    {len(OK)}")
for o in OK:    print(f"    [OK]   {o}")
print(f"\n  INFO:  {len(INFO)}")
for i in INFO:  print(f"    [INFO] {i}")
print(f"\n  WARN:  {len(WARN)}")
for w in WARN:  print(f"    [??]   {w}")
print(f"\n  FAILS: {len(FAILS)}")
for f in FAILS: print(f"    [!!]   {f}")

print(f"\n  PENDIENTE / TODO ({len(TODO)}):")
for t in TODO:
    print(f"    [ ] {t}")

print()
print("=" * 78)
print("PLAN DE EJECUCION RECOMENDADO")
print("=" * 78)

if FAILS:
    print("\n  [STOP] Hay FAILs. Resolverlos ANTES de cualquier cambio:")
    for f in FAILS:
        print(f"    - {f}")
    print()
    print("  Despues, volver a correr este preflight.")

elif WARN and any("backfill automatico NO viable" in w for w in WARN):
    print("\n  [DECISION] M: backfill NO es automatico.")
    print("  Elige:")
    print("    M1) Migracion aditiva (tecnica=NULL) — rapido, valor futuro")
    print("    M2) Migracion + migrar las 192 a TecnicaLectura — elimina sistema legacy")
    print("    M3) Congelar Flashcard — prioridad a D (recomendado)")
    print()
    print("  Elige M1/M2/M3 y pasa al siguiente paso.")
    print()
    print("  [EJECUTABLE] D: 98 ejercicios listos para seed.")
    print("    Opcion A: python scripts/_seed_densificacion_a1.py --mode placeholder --apply")
    print("    Opcion B: rellenar docs/plan_densificacion_A1_full.csv y correr --mode csv")

else:
    print("\n  [OK] Nada bloqueante. Puedes ejecutar:")
    for t in TODO:
        print(f"    - {t}")

if args.log:
    log = Path(args.log)
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(
        "PREFLIGHT\n=========\n\n"
        + "OK:\n" + "\n".join(f"  [OK]   {o}" for o in OK) + "\n\n"
        + "INFO:\n" + "\n".join(f"  [INFO] {i}" for i in INFO) + "\n\n"
        + "WARN:\n" + "\n".join(f"  [??]   {w}" for w in WARN) + "\n\n"
        + "FAILS:\n" + "\n".join(f"  [!!]   {f}" for f in FAILS) + "\n\n"
        + "TODO:\n" + "\n".join(f"  [ ] {t}" for t in TODO) + "\n",
        encoding="utf-8",
    )
    print(f"\n  [OK] log guardado en {log}")

sys.exit(1 if FAILS else 0)