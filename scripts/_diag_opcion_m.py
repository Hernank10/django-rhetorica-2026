"""_diag_opcion_m.py - Diagnostico completo para Opcion M.

Opcion M = migrar Flashcard.tecnica + nivel_mcer + backfillear 192 flashcards.

Modo: read-only. NO aplica migracion. NO modifica DB.
Analiza viabilidad real del backfill y propone plan concreto.

Uso:
    python scripts/_diag_opcion_m.py
    python scripts/_diag_opcion_m.py --log docs/DIAG_OPCION_M.md
    python scripts/_diag_opcion_m.py --csv docs/plan_backfill_flashcards.csv
"""
import os, sys, argparse, csv
from pathlib import Path
from collections import Counter

parser = argparse.ArgumentParser()
parser.add_argument("--log", default=None)
parser.add_argument("--csv", default=None)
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
from django.db.models import ForeignKey, ManyToManyField

OK, WARN, FAILS, INFO = [], [], [], []

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

def safe_get(name):
    try:
        return apps.get_model("core", name)
    except LookupError:
        return None

# ═══════════════════════════════════════════════════════════════
header("A", "SETTINGS Y MODELO BASE")
# ═══════════════════════════════════════════════════════════════
print(f"  SETTINGS_MODULE: {os.environ.get('DJANGO_SETTINGS_MODULE')}")
print(f"  USE_TZ:          {settings.USE_TZ}")
print(f"  DB engine:       {settings.DATABASES['default']['ENGINE']}")

FC = safe_get("Flashcard")
TL = safe_get("TecnicaLectura")
TX = safe_get("Texto")
EJ = safe_get("EjercicioLectura")

if not FC:
    print("  [FAIL] Modelo Flashcard no existe")
    sys.exit(1)
if not TL:
    print("  [FAIL] Modelo TecnicaLectura no existe")
    sys.exit(1)

# ═══════════════════════════════════════════════════════════════
header("B", "ESTADO ACTUAL DEL MODELO Flashcard")
# ═══════════════════════════════════════════════════════════════
campos = []
for f in FC._meta.get_fields():
    if not hasattr(f, "name"):
        continue
    tname = type(f).__name__
    rel = getattr(f, "related_model", None)
    marca = ""
    if rel is not None:
        marca = f"  -> FK({rel.__name__})"
    campos.append((f.name, tname, marca))
    print(f"  {f.name:<24} {tname:<18}{marca}")

nombres = [c[0] for c in campos]
tiene_tecnica = "tecnica" in nombres
tiene_nivel = "nivel_mcer" in nombres

print(f"\n  tiene Flashcard.tecnica:  {tiene_tecnica}")
print(f"  tiene Flashcard.nivel_mcer: {tiene_nivel}")

if tiene_tecnica:
    try:
        f = FC._meta.get_field("tecnica")
        print(f"  [OK] tecnica -> {getattr(f.related_model, '__name__', '?')}")
    except Exception as e:
        print(f"  [WARN] {e}")
else:
    INFO.append("Flashcard.tecnica NO existe (se anadira con migracion)")

if tiene_nivel:
    INFO.append("Flashcard.nivel_mcer ya existe")
else:
    INFO.append("Flashcard.nivel_mcer NO existe (se anadira con migracion)")

# ═══════════════════════════════════════════════════════════════
header("C", "DISTRIBUCION ACTUAL DE DATOS (192 flashcards)")
# ═══════════════════════════════════════════════════════════════
total = FC.objects.count()
print(f"  Total flashcards: {total}")

if total == 0:
    print("  [FAIL] DB sin flashcards — backfill trivial (0 filas)")
    sys.exit(1)

por_tipo = Counter(FC.objects.exclude(tipo="").values_list("tipo", flat=True))
por_cat = Counter(FC.objects.exclude(categoria_gramatical="").values_list("categoria_gramatical", flat=True))
por_idioma = Counter(FC.objects.exclude(idioma="").values_list("idioma", flat=True))

print(f"\n  Por tipo:               {dict(por_tipo)}")
print(f"  Por categoria_gramatical: {dict(por_cat)}")
print(f"  Por idioma:             {dict(por_idioma)}")

# Distribucion de largo de 'frente' (util para detectar patrones)
largos = [len(fc.frente or "") for fc in FC.objects.all()[:50]]
if largos:
    print(f"\n  Largo 'frente' (muestra 50): min={min(largos)} max={max(largos)} avg={sum(largos)//len(largos)}")

# ═══════════════════════════════════════════════════════════════
header("D", "ESTRATEGIA DE BACKFILL (viabilidad real)")
# ═══════════════════════════════════════════════════════════════

def header_sub(n, t):
    print(f"\n  --- {n}. {t} ---")

# D.1 fuente_id -> TecnicaLectura.id
header_sub("D.1", "fuente_id -> TecnicaLectura.id (directo)")
src_qs = FC.objects.exclude(fuente_id__isnull=True).exclude(fuente_id=0)
n_src = src_qs.count()
print(f"  fuente_id poblado (no null, no 0): {n_src}/{total}")
estrategia_fuente = "NO_VIABLE"
if n_src > 0:
    ids = list(src_qs.values_list("fuente_id", flat=True)[:20])
    ids_set = set(ids)
    tl_ids = set(TL.objects.filter(id__in=ids).values_list("id", flat=True))
    overlap = ids_set & tl_ids
    print(f"  fuente_id que coinciden con TecnicaLectura.id: {len(overlap)}/{len(ids_set)}")
    if overlap:
        estrategia_fuente = "PARCIAL"
    else:
        print(f"  [WARN] fuente_id NO matchea TecnicaLectura.id")
        print(f"         (probablemente apunta a otra tabla: Texto, EjercicioLectura, etc.)")
else:
    print(f"  [WARN] fuente_id vacio -> NO sirve para backfill automatico")

# D.2 categoria_gramatical -> proceso
header_sub("D.2", "categoria_gramatical -> TecnicaLectura.proceso")
for cat, n in por_cat.most_common(5):
    matches = TL.objects.filter(proceso__icontains=cat).count()
    print(f"  {cat!r:<25} -> {matches} tecnicas con proceso ~= {cat!r}")
    if matches == 0:
        print(f"      [WARN] sin matches directos")

# D.3 Texto asociado (heuristica)
header_sub("D.3", "Texto asociado a flashcards (si hubiera fuente_id -> Texto)")
if TX:
    print(f"  Textos disponibles: {TX.objects.count()}")
    for tx in TX.objects.order_by("id")[:3]:
        print(f"    id={tx.id}  nivel={tx.nivel_mcer}  {tx.titulo[:50]}")

# D.4 Heuristica manual
header_sub("D.4", "Conclusion de viabilidad")
if estrategia_fuente == "PARCIAL":
    print(f"  [OK] Backfill PARCIAL automatico posible via fuente_id")
    print(f"       + revision manual para el resto")
elif n_src == 0 and len(por_cat) == 1:
    print(f"  [FAIL] Backfill automatico NO es posible con los datos actuales:")
    print(f"         - fuente_id: 0/{total} poblado")
    print(f"         - categoria_gramatical: solo 1 valor ({list(por_cat.keys())[0]!r})")
    print(f"         - tipo: solo 1 valor ({list(por_tipo.keys())[0]!r})")
    print(f"\n  Opciones reales:")
    print(f"    A) Dejar tecnica=NULL en 192, clasificar a mano en admin (recomendado)")
    print(f"    B) Asignar todas a UNA tecnica A1 generica (impreciso, pero rapido)")
    print(f"    C) Backfill con heuristica por 'frente' (si hay patron repetido)")
    WARN.append("Backfill automatico NO viable: requiere intervencion manual")

# ═══════════════════════════════════════════════════════════════
header("E", "IMPACTO EN OTROS MODULOS")
# ═══════════════════════════════════════════════════════════════

# E.1 Vista flashcards
vp = Path("core/views_flashcards.py")
if not vp.exists():
    # buscar en views_flashcards*
    candidatos = list(Path("core").glob("views_flashcards*.py"))
    vp = candidatos[0] if candidatos else None

if vp and vp.exists():
    txt = vp.read_text(encoding="utf-8", errors="replace")
    usos = []
    for pat in ("Flashcard.objects", "nivel_mcer", "tecnica"):
        n = txt.count(pat)
        if n:
            usos.append(f"{pat}={n}")
    print(f"  Vista flashcards: {vp}")
    print(f"  Usos actuales:    {usos or '(ninguno)'}")
    if "nivel_mcer" not in txt:
        INFO.append("Vista flashcards NO filtra por nivel_mcer (se puede anadir tras migracion)")
else:
    print("  [WARN] no se encontro vista de flashcards")

# E.2 Admin
ma = admin.site._registry.get(FC)
if ma:
    lf = list(getattr(ma, "list_filter", ()) or ())
    ac = list(getattr(ma, "autocomplete_fields", ()) or ())
    se = list(getattr(ma, "search_fields", ()) or ())
    print(f"\n  FlashcardAdmin.list_filter:          {lf}")
    print(f"  FlashcardAdmin.autocomplete_fields:  {ac}")
    print(f"  FlashcardAdmin.search_fields:        {se}")
    print(f"  Necesita anadir: 'nivel_mcer' a list_filter, 'tecnica' a autocomplete_fields")
else:
    print("\n  [WARN] Flashcard no registrado en admin")
    WARN.append("FlashcardAdmin no existe")

# E.3 Review (relacion inversa)
R = safe_get("Review")
if R:
    n_rev = R.objects.count()
    print(f"\n  Review: {n_rev} filas (relacion FK a Flashcard no se rompe con SET_NULL)")

# E.4 Tests
tests_ok = 0
for pat in ("core/tests/test_services_srs.py", "core/tests/test_services_srs_db.py"):
    if Path(pat).exists():
        tests_ok += 1
print(f"\n  Tests SRS existentes: {tests_ok} archivos")
if tests_ok:
    INFO.append(f"{tests_ok} archivos de tests SRS (verificar tras migracion)")

# ═══════════════════════════════════════════════════════════════
header("F", "PLAN DE MIGRACION CONCRETO")
# ═══════════════════════════════════════════════════════════════

print("""
  Paso 1: Editar core/models_lectura.py (clase Flashcard)
  ────────────────────────────────────────────────────────
    class Flashcard(models.Model):
        # ... campos existentes ...
        tecnica = models.ForeignKey(
            'TecnicaLectura',
            on_delete=models.SET_NULL,
            null=True, blank=True,
            related_name='flashcards',
            help_text='TecnicaLectura a la que pertenece (opcional)',
        )
        nivel_mcer = models.CharField(
            max_length=2,
            choices=[('A1','A1'),('A2','A2'),('B1','B1'),
                     ('B2','B2'),('C1','C1'),('C2','C2')],
            blank=True, default='',
            help_text='Nivel MCER (opcional, derivable de tecnica)',
        )

  Paso 2: Migracion
  ────────────────────────────────────────────────────────
    python manage.py makemigrations core
    python manage.py migrate

  Paso 3: Admin (core/admin_lectura.py)
  ────────────────────────────────────────────────────────
    @admin.register(Flashcard)
    class FlashcardAdmin(admin.ModelAdmin):
        list_filter = (..., 'nivel_mcer', 'tecnica')
        autocomplete_fields = (..., 'tecnica')
        search_fields = (..., 'tecnica__titulo')

  Paso 4: Backfill (decidir estrategia A, B o C de la seccion D.4)
  ────────────────────────────────────────────────────────
    # Estrategia A (recomendada): dejar tecnica=NULL, clasificar en admin
    # Estrategia B: asignar todas a UNA tecnica A1
    # Estrategia C: heuristica por 'frente'

  Paso 5: Vista flashcards (filtrar por nivel, opcional)
  ────────────────────────────────────────────────────────
    qs = Flashcard.objects.filter(estudiante=user)
    if user.nivel_mcer:
        qs = qs.filter(tecnica__nivel_mcer=user.nivel_mcer)

  Paso 6: Tests + pilot
  ────────────────────────────────────────────────────────
    pytest core/tests/test_services_srs*.py
    python scripts/pilot_test.py
    python scripts/diag_all.py
""")

# ═══════════════════════════════════════════════════════════════
header("G", "VEREDICTO")
# ═══════════════════════════════════════════════════════════════
print(f"\n  Modelo actual:          {'con tecnica' if tiene_tecnica else 'SIN tecnica'}")
print(f"  Modelo actual:          {'con nivel_mcer' if tiene_nivel else 'SIN nivel_mcer'}")
print(f"  Datos backfilleables:   {n_src}/{total} por fuente_id")
print(f"  Backfill automatico:    {'PARCIAL' if estrategia_fuente == 'PARCIAL' else 'NO VIABLE'}")
print(f"  Flashcards afectadas:   {total}")

print(f"\n  OK:    {len(OK)}")
for o in OK: print(f"    [OK]   {o}")
print(f"  INFO:  {len(INFO)}")
for i in INFO: print(f"    [INFO] {i}")
print(f"  WARN:  {len(WARN)}")
for w in WARN: print(f"    [??]   {w}")
print(f"  FAILS: {len(FAILS)}")
for f in FAILS: print(f"    [!!]   {f}")

print()
print("  RECOMENDACION:")
if not tiene_tecnica or not tiene_nivel:
    print("    Ejecutar migracion (Paso 1-3). El backfill automatico")
    print("    NO es viable: los 192 flashcards requieren clasificacion")
    print("    manual O aceptar tecnica=NULL por ahora.")
    print()
    print("    Proximo paso: te paso scripts/_apply_opcion_m.py con")
    print("    la migracion + backfill segun estrategia elegida.")
else:
    print("    Migracion ya aplicada. Backfill: 192/total pendientes.")

if args.csv:
    path = Path(args.csv)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["flashcard_id", "frente", "categoria_actual", "tipo_actual",
                    "nivel_sugerido", "tecnica_sugerida_id", "razon"])
        for fc in FC.objects.all()[:200]:
            w.writerow([fc.id, (fc.frente or "")[:40],
                        fc.categoria_gramatical, fc.tipo,
                        "", "", "manual_revisar"])
    print(f"\n  [OK] Plan exportado a {path} ({min(200, total)} filas)")

if args.log:
    log = Path(args.log)
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(
        "Opcion M - Diagnostico\n"
        "======================\n\n"
        + "\n".join(f"[OK]   {o}" for o in OK) + "\n"
        + "\n".join(f"[INFO] {i}" for i in INFO) + "\n"
        + "\n".join(f"[??]   {w}" for w in WARN) + "\n"
        + "\n".join(f"[!!]   {f}" for f in FAILS),
        encoding="utf-8",
    )
    print(f"\n  [OK] log guardado en {log}")

sys.exit(1 if FAILS else 0)