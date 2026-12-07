"""_diag_naive_fix.py - Diagnostico del RuntimeWarning naive datetime
Detecta TODAS las fuentes y verifica que seccion [11] use cliente correcto.
Solo lectura. Propone fixes pero no los aplica.
"""
import sys, os, warnings, re
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.conf import settings
from pathlib import Path
from django.urls import resolve, Resolver404

U = get_user_model()
OK, WARN, FAILS = [], [], []

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

# ── A. USE_TZ y TIME_ZONE ──
header("A", "Settings")
print(f"  USE_TZ:    {getattr(settings, 'USE_TZ', None)}")
print(f"  TIME_ZONE: {getattr(settings, 'TIME_ZONE', None)}")

# ── B. Localizar fuentes naive conocidas ──
header("B", "Fuentes naive en core/ (con line numbers)")
CANDIDATOS = [
    ("core/views_profesor.py",    95, "date.today() - timedelta(days=30)"),
    ("core/views_profesor.py",   715, "dia = hoy - timedelta(days=29 - i)"),
    ("core/views_estudiante.py", 127, "inicio = dia.replace(...)"),
    ("core/views_estudiante.py", 405, "inicio = dia.replace(...)"),
    ("core/services/tareas.py",  101, "hace_7d = timezone.now() - ..."),
]
for path, line, desc in CANDIDATOS:
    p = Path(path)
    if not p.exists():
        print(f"  [MISS] {path}")
        continue
    lines = p.read_text(encoding="utf-8").split("\n")
    if line <= len(lines):
        actual = lines[line-1].strip()
        naive = "date.today" in actual and "make_aware" not in actual
        mark = "[NAIVE]" if naive else "[OK]"
        print(f"  {mark:<7} {path}:{line}")
        print(f"           {actual[:80]}")
    else:
        print(f"  [MISS] {path}:{line}")

# ── C. Vista servidora de /profesor/estudiantes/metricas/ ──
header("C", "Vista servidora de /profesor/estudiantes/metricas/")
try:
    m = resolve("/profesor/estudiantes/metricas/")
    print(f"  Vista: {m.func.__module__}.{m.func.__name__}")
    try:
        src = __import__(m.func.__module__, fromlist=['x'])
        import inspect
        src_lines = inspect.getsource(src).split("\n")
        print(f"  Modulo: {src.__file__}")
    except Exception:
        pass
except Exception as e:
    print(f"  [FAIL] {e}"); FAILS.append(f"resolve metricas: {e}")

# ── D. Ejercitar la vista con PROFESOR + captura warnings ──
header("D", "Ejecutar /profesor/estudiantes/metricas/ con catch_warnings")
prof = U.objects.filter(username__startswith="testprofe").first()
if not prof:
    grp = Group.objects.filter(name="Profesor").first()
    prof = grp.user_set.first() if grp else None

if not prof:
    print("  [SKIP] Sin profesor disponible")
    WARN.append("No hay profesor para ejercitar metricas")
else:
    print(f"  Usuario: {prof.username}")
    c = Client(); c.force_login(prof)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            r = c.get("/profesor/estudiantes/metricas/")
            print(f"  HTTP status: {r.status_code}")
        except Exception as e:
            print(f"  [EXC] {e}")
            FAILS.append(f"metricas EXC: {e}")
            r = None
    naive_warns = [w for w in caught if "naive datetime" in str(w.message)]
    if naive_warns:
        print(f"  [FAIL] {len(naive_warns)} naive warning(s) capturados:")
        for w in naive_warns[:3]:
            print(f"    Origen: {w.filename}:{w.lineno}")
            print(f"    Mensaje: {str(w.message)[:100]}")
        FAILS.append(f"{len(naive_warns)} naive warnings en metricas")
    else:
        print(f"  [OK] Sin naive warnings")
        OK.append("metricas sin naive warnings")

# ── E. Estado de seccion [11] del pilot ──
header("E", "Estado de seccion [11] del pilot_test.py")
pilot = Path("scripts/pilot_test.py")
if pilot.exists():
    txt = pilot.read_text(encoding="utf-8")
    has_11 = "[11] WARNINGS" in txt or "header(11," in txt
    uses_prof = "_c_prof" in txt
    uses_est = "for url in [" in txt and "estudiantes/metricas" in txt
    print(f"  Seccion [11] existe:      {has_11}")
    print(f"  Usa _c_prof:              {uses_prof}")
    print(f"  Aun usa loop viejo:       {uses_est}")
    if not has_11:
        print("  [FAIL] Seccion [11] no existe")
        FAILS.append("[11] no existe en pilot_test.py")
    elif not uses_prof:
        print("  [WARN] Seccion [11] NO usa cliente profesor")
        print("         → warning real no se captura (403 silencioso)")
        WARN.append("[11] no usa cliente profesor para ruta profesor")
    else:
        print("  [OK] Seccion [11] usa cliente correcto")
        OK.append("[11] usa cliente profesor")
else:
    print("  [FAIL] pilot_test.py no existe")
    FAILS.append("pilot_test.py no existe")

# ── F. Fuentes potenciales extra ──
header("F", "Otras construcciones date.today() en el proyecto")
found_extra = []
for p in Path("core").rglob("*.py"):
    if p.name.startswith("test_") or "migrations" in str(p):
        continue
    for i, line in enumerate(p.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        stripped = line.strip()
        if "date.today()" in stripped and "make_aware" not in stripped:
            found_extra.append((str(p), i, stripped[:90]))
if found_extra:
    print(f"  Encontradas {len(found_extra)} ocurrencias adicionales:")
    for path, line, code in found_extra[:15]:
        print(f"    {path}:{line}: {code}")
else:
    print("  (ninguna fuera de las ya listadas en [B])")

# ── G. Fix propuesto para views_profesor.py:95 ──
header("G", "Fix propuesto (no aplicado)")
print("  Archivo: core/views_profesor.py")
print("  Linea:   95")
print()
print("  ANTES:")
print("    hace_30 = date.today() - timedelta(days=30)")
print()
print("  DESPUES:")
print("    hace_30 = timezone.now() - timedelta(days=30)")
print()
print("  Razon:")
print("    date.today() retorna un `date` naive. Django con USE_TZ=True")
print("    lo convierte a datetime naive a medianoche → RuntimeWarning.")
print("    timezone.now() ya retorna datetime aware. El filter")
print("    `completado_en__gte=hace_30` acepta datetime aware sin warning.")
print()
print("  Requiere:")
print("    from django.utils import timezone  # ya importado? verifiquemos")
# Verificar si timezone esta importado
vp = Path("core/views_profesor.py")
if vp.exists():
    txt_vp = vp.read_text(encoding="utf-8")
    has_tz = "from django.utils import timezone" in txt_vp
    print(f"    timezone importado en views_profesor.py: {has_tz}")
    if not has_tz:
        print("    [FIX REQUERIDO] anadir: from django.utils import timezone")

# ── RESUMEN ──
print(); print("=" * 78); print("VEREDICTO DIAGNOSTICO"); print("=" * 78)
for o in OK:    print(f"  [OK] {o}")
for w in WARN:  print(f"  [??] {w}")
for f in FAILS: print(f"  [!!] {f}")

if FAILS:
    print()
    print("  *** {} fallo(s) — ver seccion G para fix propuesto ***".format(len(FAILS)))
    sys.exit(1)
else:
    print()
    print("  *** DIAGNOSTICO OK — aplicar seccion G y commit ***")