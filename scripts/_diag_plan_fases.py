"""_diag_plan_fases.py - Diagnostico de los 4 bloques del plan de cierre.

Read-only. NO modifica nada.

Uso:
    python scripts/_diag_plan_fases.py
    python scripts/_diag_plan_fases.py --log docs/DIAG_PLAN_FASES.md
"""
import os, sys, argparse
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

OK, WARN, FAILS, INFO = [], [], [], []

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

def safe_get(name):
    try:
        return apps.get_model("core", name)
    except LookupError:
        return None

# ═══════════════════════════════════════════════════════════════
header("A", "ESTADO GENERAL")
# ═══════════════════════════════════════════════════════════════

gitignore = Path(".gitignore")
gi_txt = gitignore.read_text(encoding="utf-8", errors="replace") if gitignore.exists() else ""
print(f"  SETTINGS_MODULE: {os.environ.get('DJANGO_SETTINGS_MODULE')}")
print(f"  DEBUG:           {settings.DEBUG}")
print(f"  .gitignore:")
for pat in ("docs/plan_*.csv", "backups/", "docs/DIAG_*.md"):
    print(f"    {pat:<25} {'[OK]' if pat in gi_txt else '[MISS]'}")

try:
    import subprocess
    r = subprocess.run(["git", "status", "--short"], capture_output=True, text=True, timeout=5)
    if r.returncode == 0:
        lines = [l for l in r.stdout.split("\n") if l.strip()]
        print(f"\n  git status --short: {len(lines)} archivo(s)")
        for l in lines[:8]:
            print(f"    {l}")
except Exception:
    pass

TL = safe_get("TecnicaLectura")
TX = safe_get("Texto")
EJ = safe_get("EjercicioLectura")
FC = safe_get("Flashcard")

if not TL or not EJ:
    print("\n  [FAIL] Modelos MCER no existen")
    sys.exit(1)

print(f"\n  Conteos:")
print(f"    TecnicaLectura:   {TL.objects.count()}")
print(f"    EjercicioLectura: {EJ.objects.count()}")
print(f"    Flashcard:        {FC.objects.count() if FC else '?'}")

# ═══════════════════════════════════════════════════════════════
header("B", "BLOQUE 1 - Cierre administrativo (.gitignore CSVs)")
# ═══════════════════════════════════════════════════════════════

b1_done = "docs/plan_*.csv" in gi_txt
if b1_done:
    print("  [OK] .gitignore ignora 'docs/plan_*.csv'")
    OK.append("Bloque 1: gitignore CSVs OK")
else:
    print("  [MISS] .gitignore NO ignora 'docs/plan_*.csv'")
    print("     Accion: Add-Content .gitignore 'docs/plan_*.csv'")
    WARN.append("Bloque 1: pendiente .gitignore de CSVs")

for csv in ("docs/plan_densificacion_A1.csv", "docs/plan_flashcards.csv"):
    p = Path(csv)
    print(f"  [{'OK' if p.exists() else 'INFO'}] {csv} {'(' + str(p.stat().st_size) + ' bytes)' if p.exists() else '(regenerable)'}")

# ═══════════════════════════════════════════════════════════════
header("C", "BLOQUE 2 - Opcion M (Flashcard.tecnica + nivel_mcer)")
# ═══════════════════════════════════════════════════════════════

b2_modelo = False
b2_db = False
b2_admin = False

if not FC:
    print("  [FAIL] Modelo Flashcard no existe")
    FAILS.append("Flashcard no existe")
else:
    fc_fields = [f.name for f in FC._meta.get_fields() if hasattr(f, "name")]
    print(f"  Campos actuales: {fc_fields}")

    # Modelo: FK tecnica
    try:
        f = FC._meta.get_field("tecnica")
        rel = getattr(f, "related_model", None)
        if rel and rel.__name__ == "TecnicaLectura":
            print(f"  [OK] modelo.tecnica -> FK(TecnicaLectura)")
            b2_modelo = True
        else:
            print(f"  [WARN] modelo.tecnica existe pero no apunta a TecnicaLectura")
    except Exception:
        print(f"  [MISS] modelo.tecnica NO existe")
        print(f"         Editar core/models_lectura.py")

    # Modelo: nivel_mcer
    try:
        FC._meta.get_field("nivel_mcer")
        print(f"  [OK] modelo.nivel_mcer existe")
    except Exception:
        print(f"  [MISS] modelo.nivel_mcer NO existe")

    # DB: migracion aplicada?
    if b2_modelo:
        try:
            list(FC.objects.filter(nivel_mcer="").values_list("nivel_mcer", flat=True)[:1])
            print(f"  [OK] DB tiene las columnas (migracion aplicada)")
            b2_db = True
        except Exception as e:
            print(f"  [MISS] DB no tiene columnas: {str(e)[:100]}")
            print(f"         Accion: manage.py migrate")

    # Admin
    try:
        ma = admin.site._registry.get(FC)
        if ma:
            lf = getattr(ma, "list_filter", ()) or ()
            ac = getattr(ma, "autocomplete_fields", ()) or ()
            if "nivel_mcer" in lf:
                print(f"  [OK] FlashcardAdmin.list_filter incluye 'nivel_mcer'")
                b2_admin = True
            else:
                print(f"  [MISS] FlashcardAdmin.list_filter sin 'nivel_mcer'")
            if "tecnica" in ac:
                print(f"  [OK] FlashcardAdmin.autocomplete_fields incluye 'tecnica'")
            else:
                print(f"  [MISS] FlashcardAdmin.autocomplete_fields sin 'tecnica'")
        else:
            print("  [WARN] Flashcard no registrado en admin")
    except Exception as e:
        print(f"  [WARN] {e}")

b2_done = b2_modelo and b2_db
if b2_done:
    OK.append("Bloque 2: Opcion M aplicada")
else:
    WARN.append("Bloque 2: Opcion M pendiente")

# ═══════════════════════════════════════════════════════════════
header("D", "BLOQUE 3 - Opcion D (densificar A1 a 2.00 ej/tec)")
# ═══════════════════════════════════════════════════════════════

seed = Path("scripts/_seed_densificacion_a1.py")
plan = Path("docs/plan_densificacion_A1.csv")
print(f"  Seed script:  {'[OK] existe' if seed.exists() else '[MISS] no existe'}")
print(f"  Plan CSV:     {'[OK] existe' if plan.exists() else '[MISS] no existe'}")

a1_ids = list(TL.objects.filter(nivel_mcer="A1").values_list("id", flat=True))
ej_por_tec = Counter(EJ.objects.filter(tecnica_id__in=a1_ids).values_list("tecnica_id", flat=True))
counts = [ej_por_tec.get(tid, 0) for tid in a1_ids]
total_ej = sum(counts)
ratio = total_ej / len(counts) if counts else 0

print(f"\n  Estado de A1:")
print(f"    Tecnicas:          {len(a1_ids)}")
print(f"    Ejercicios:        {total_ej}")
print(f"    Ratio ej/tecnica:  {ratio:.2f}")
print(f"    Target:            2.00")

dist = Counter(counts)
print(f"\n  Distribucion (ejercicios/tecnica):")
for k in sorted(dist.keys()):
    print(f"    {k}: {dist[k]} tecnicas")

if ratio >= 2.00:
    OK.append(f"Bloque 3: A1 densificado ({ratio:.2f} ej/tec)")
elif ratio > 0:
    faltan = sum(1 for c in counts if c < 2)
    WARN.append(f"Bloque 3: A1 a {ratio:.2f} ej/tec (faltan {len(a1_ids) * 2 - total_ej})")

# ═══════════════════════════════════════════════════════════════
header("E", "BLOQUE 4 - Blindaje (pilot [13], docs)")
# ═══════════════════════════════════════════════════════════════

pilot = Path("scripts/pilot_test.py")
b4_pilot = False
if pilot.exists():
    pilot_txt = pilot.read_text(encoding="utf-8", errors="replace")
    b4_pilot = ("[13] DENSIFICACION" in pilot_txt) or ("DENSIFICACION_A1" in pilot_txt)
    print(f"  pilot_test.py: {'[OK] tiene seccion [13] DENSIFICACION' if b4_pilot else '[MISS] falta seccion [13]'}")
else:
    print("  [FAIL] pilot_test.py no existe")
    FAILS.append("pilot_test.py no existe")

docs = Path("docs/CIERRE_AUDITORIA_MCER.md")
b4_docs = False
if docs.exists():
    docs_txt = docs.read_text(encoding="utf-8", errors="replace")
    markers = ["Opcion M", "Opción M", "Flashcard.tecnica", "densificacion", "densificación"]
    found = [m for m in markers if m.lower() in docs_txt.lower()]
    b4_docs = bool(found)
    print(f"  CIERRE_AUDITORIA_MCER.md: {'[OK] ' + str(found) if found else '[MISS] no documenta fases M/D'}")
else:
    print("  [WARN] docs/CIERRE_AUDITORIA_MCER.md no existe")

b4_done = b4_pilot and b4_docs
if b4_done:
    OK.append("Bloque 4: blindaje completo")
else:
    WARN.append("Bloque 4: blindaje pendiente")

# ═══════════════════════════════════════════════════════════════
header("F", "VEREDICTO Y ACCIONES")
# ═══════════════════════════════════════════════════════════════

print(f"\n  Bloque 1 (admin):     {'COMPLETO' if b1_done else 'PENDIENTE'}")
print(f"  Bloque 2 (Opcion M):  {'COMPLETO' if b2_done else 'PENDIENTE'}")
print(f"  Bloque 3 (Opcion D):  {'COMPLETO' if ratio >= 2.00 else f'PENDIENTE ({ratio:.2f} ej/tec)'}")
print(f"  Bloque 4 (blindaje):  {'COMPLETO' if b4_done else 'PENDIENTE'}")

print()
if OK:
    print(f"  OK: {len(OK)}")
    for o in OK: print(f"    [OK] {o}")
if WARN:
    print(f"  WARN: {len(WARN)}")
    for w in WARN: print(f"    [??] {w}")
if FAILS:
    print(f"  FAILS: {len(FAILS)}")
    for f in FAILS: print(f"    [!!] {f}")

print()
print("  ACCIONES SUGERIDAS POR BLOQUE:")
if not b1_done:
    print("    [B1] Add-Content .gitignore 'docs/plan_*.csv'")
    print("         git add .gitignore")
    print("         git commit -m 'chore: ignora docs/plan_*.csv'")
if not b2_done:
    print("    [B2] 1. Editar core/models_lectura.py (anadir Flashcard.tecnica + nivel_mcer)")
    print("         2. manage.py makemigrations core && manage.py migrate")
    print("         3. Editar core/admin_lectura.py (list_filter + autocomplete_fields)")
if ratio < 2.00:
    print(f"    [B3] 1. Escribir scripts/_seed_densificacion_a1.py")
    print(f"         2. Dry-run: python scripts/_seed_densificacion_a1.py")
    print(f"         3. Apply:   python scripts/_seed_densificacion_a1.py --apply")
if not b4_done:
    print("    [B4] 1. Anadir seccion [13] DENSIFICACION_A1 a scripts/pilot_test.py")
    print("         2. Anadir 'Fases M-D' a docs/CIERRE_AUDITORIA_MCER.md")

if args.log:
    log = Path(args.log)
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(
        f"Bloque1: {'COMPLETO' if b1_done else 'PENDIENTE'}\n"
        f"Bloque2: {'COMPLETO' if b2_done else 'PENDIENTE'}\n"
        f"Bloque3: {'COMPLETO' if ratio >= 2.00 else f'PENDIENTE ({ratio:.2f})'}\n"
        f"Bloque4: {'COMPLETO' if b4_done else 'PENDIENTE'}\n\n"
        + "\n".join(f"[OK] {o}" for o in OK) + "\n\n"
        + "\n".join(f"[??] {w}" for w in WARN) + "\n\n"
        + "\n".join(f"[!!] {f}" for f in FAILS),
        encoding="utf-8",
    )
    print(f"\n  [OK] log guardado en {log}")

sys.exit(1 if FAILS else 0)