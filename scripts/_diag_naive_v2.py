"""_diag_naive_v2.py - Aisla la URL exacta que dispara el RuntimeWarning.
Prueba CADA ruta de la seccion [4] del pilot con catch_warnings individual.
"""
import sys, os, warnings, traceback
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from django.conf import settings
from pathlib import Path

U = get_user_model()
FAILS, OK, WARN = [], [], []

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

# ── A. Settings ──
header("A", "Settings")
print(f"  USE_TZ:    {settings.USE_TZ}")
print(f"  TIME_ZONE: {settings.TIME_ZONE}")

# ── B. Candidatos naive ──
header("B", "Candidatos naive (archivo:linea)")
CANDIDATOS = [
    ("core/views_profesor.py",    95, "date.today() - timedelta(days=30)", "vista dashboard /profesor/"),
    ("core/views_profesor.py",   715, "dia = hoy - timedelta(...)",          "vista estadisticas_dashboard"),
    ("core/views_estudiante.py", 127, "inicio = dia.replace(...)",           "vista dashboard estudiante"),
    ("core/views_estudiante.py", 405, "inicio = dia.replace(...)",           "vista estadisticas estudiante"),
    ("core/views_flashcards_sesion.py", 39, "proxima_revision = date.today() + ...", "srs revisiones"),
]
for path, line, desc, vista in CANDIDATOS:
    p = Path(path)
    if not p.exists():
        print(f"  [MISS] {path}"); continue
    lines = p.read_text(encoding="utf-8").split("\n")
    if line <= len(lines):
        actual = lines[line-1].strip()
        naive = "date.today" in actual
        mark = "[NAIVE]" if naive else "[OK]"
        print(f"  {mark:<7} {path}:{line}  ({vista})")
        print(f"           {actual[:80]}")

# ── C. Probar CADA URL de la seccion [4] con catch_warnings individual ──
header("C", "Aislamiento por URL (seccion [4] del pilot)")
prof = U.objects.filter(username="testprofe01").first()
if not prof:
    from django.contrib.auth.models import Group
    grp = Group.objects.filter(name="Profesor").first()
    prof = grp.user_set.first() if grp else None
if not prof:
    print("  [SKIP] sin profesor"); FAILS.append("sin profesor")
else:
    print(f"  Usuario: {prof.username}")
    prof_routes = ["/", "/profesor/", "/profesor/estudiantes/metricas/",
                   "/profesor/certificaciones/", "/lectura/"]
    url_to_warn = {}
    for url in prof_routes:
        c = Client(); c.force_login(prof)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            try:
                r = c.get(url)
                status = r.status_code
            except Exception as e:
                print(f"  [EXC] {url}: {e}"); FAILS.append(f"EXC {url}"); continue
        nw = [w for w in caught if "naive datetime" in str(w.message)]
        if nw:
            url_to_warn[url] = nw
            print(f"  [NAIVE] {url} -> {status}  ({len(nw)} warning(s))")
            for w in nw[:2]:
                print(f"          {str(w.message)[:110]}")
                print(f"          Origen real: {w.filename}:{w.lineno}")
        else:
            print(f"  [OK]    {url} -> {status}")
    if not url_to_warn:
        WARN.append("Ninguna URL dispara el warning (¿ya parcheado?)")
    else:
        culpables = list(url_to_warn.keys())
        print(f"\n  >>> URL(s) culpable(s): {culpables}")
        FAILS.append(f"URLs con naive: {culpables}")

# ── D. Verificar campo proxima_revision (DateField vs DateTimeField) ──
header("D", "Tipo de campo proxima_revision (flashcards)")
from django.apps import apps
try:
    FC = apps.get_model("core", "Flashcard")
    fld = FC._meta.get_field("proxima_revision")
    tipo = type(fld).__name__
    es_datetime = "DateTime" in tipo
    print(f"  Campo:  {FC.__name__}.proxima_revision")
    print(f"  Tipo:   {tipo}")
    if es_datetime:
        print(f"  [WARN] Es DateTimeField → date.today() tambien dispara naive")
        WARN.append("proxima_revision es DateTimeField, tambien naive")
    else:
        print(f"  [OK]   Es DateField → date.today() es correcto, no dispara naive")
        OK.append("proxima_revision es DateField")
except Exception as e:
    print(f"  [SKIP] {e}")

# ── E. Estado de seccion [11] del pilot ──
header("E", "Estado de seccion [11] del pilot_test.py")
pilot = Path("scripts/pilot_test.py")
if pilot.exists():
    txt = pilot.read_text(encoding="utf-8")
    has_11 = "[11] WARNINGS" in txt or "header(11," in txt
    uses_prof = "_c_prof" in txt
    print(f"  Seccion [11] existe:      {has_11}")
    print(f"  Usa _c_prof:              {uses_prof}")
    if not uses_prof:
        WARN.append("[11] no usa cliente profesor")
else:
    FAILS.append("pilot_test.py no existe")

# ── F. Fix propuesto ──
header("F", "Fix propuesto (no aplicado)")
print("  Archivo: core/views_profesor.py")
print("  Linea:   95  (dentro de la vista `dashboard` -> /profesor/)")
print()
print("  ANTES:")
print("    hace_30 = date.today() - timedelta(days=30)")
print()
print("  DESPUES:")
print("    hace_30 = timezone.now() - timedelta(days=30)")
print()
vp = Path("core/views_profesor.py")
if vp.exists():
    txt_vp = vp.read_text(encoding="utf-8")
    print(f"  timezone importado en views_profesor.py: {'from django.utils import timezone' in txt_vp}")

# ── RESUMEN ──
print(); print("=" * 78); print("VEREDICTO"); print("=" * 78)
for o in OK:    print(f"  [OK] {o}")
for w in WARN:  print(f"  [??] {w}")
for f in FAILS: print(f"  [!!] {f}")
if FAILS:
    print(f"\n  *** {len(FAILS)} fallo(s) — ver seccion F ***"); sys.exit(1)
print("\n  *** DIAG OK — aplicar seccion F ***")