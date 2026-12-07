"""_diag_pilot_fails.py - Diagnostico de los 9 FAIL + 1 WARN + RuntimeWarning del pilot test"""
import sys, os
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()

from django.contrib import admin
from django.urls import resolve, Resolver404, get_resolver
from django.contrib.auth import get_user_model
from django.conf import settings

from core.models_lectura import TecnicaLectura, Texto, EjercicioLectura

U = get_user_model()
FAILS, OK, WARN = [], [], []

def header(n, title):
    print(); print("=" * 78); print(f"[{n}] {title}"); print("=" * 78)

# ── A. Registro en admin ────────────────────────────────────────────
header("A", "ADMIN - modelos registrados en admin.site")
registered = admin.site._registry
print(f"  Total modelos registrados: {len(registered)}")
for model, ma in sorted(registered.items(), key=lambda x: (x[0]._meta.app_label, x[0].__name__)):
    print(f"    {model._meta.app_label}.{model.__name__:<28} -> {type(ma).__name__}")

tl_registered = TecnicaLectura in registered
print(f"\n  TecnicaLectura en admin.site._registry: {tl_registered}")
if tl_registered:
    OK.append("TecnicaLectura registrada en admin")
    ma = registered[TecnicaLectura]
    print(f"    ModelAdmin:     {type(ma).__module__}.{type(ma).__name__}")
    print(f"    list_display:   {getattr(ma, 'list_display', None)}")
    print(f"    search_fields:  {getattr(ma, 'search_fields', None)}")
    print(f"    list_filter:    {getattr(ma, 'list_filter', None)}")
    print(f"    ordering:       {getattr(ma, 'ordering', None)}")
    print(f"    readonly_fields:{getattr(ma, 'readonly_fields', None)}")
    # Check list_display fields exist
    for f in (getattr(ma, 'list_display', ()) or ()):
        if f in ('__str__', 'pk', 'id'): continue
        try:
            TecnicaLectura._meta.get_field(f)
        except Exception:
            print(f"    [FAIL] list_display referencia campo inexistente: {f!r}")
            FAILS.append(f"TecnicaLectura.list_display campo inexistente: {f!r}")
else:
    FAILS.append("TecnicaLectura NO esta registrada en admin.site")

# ── B. app_label / model_name ───────────────────────────────────────
header("B", "META de TecnicaLectura")
print(f"  app_label:  {TecnicaLectura._meta.app_label!r}")
print(f"  model_name: {TecnicaLectura._meta.model_name!r}")
print(f"  db_table:   {TecnicaLectura._meta.db_table!r}")
print(f"  URL esperada: /admin/{TecnicaLectura._meta.app_label}/{TecnicaLectura._meta.model_name}/")

# ── C. Resolución de URLs del admin ─────────────────────────────────
header("C", "URL RESOLUTION del admin")
urls = [
    "/admin/",
    "/admin/core/",
    f"/admin/{TecnicaLectura._meta.app_label}/{TecnicaLectura._meta.model_name}/",
    f"/admin/{TecnicaLectura._meta.app_label}/{TecnicaLectura._meta.model_name}/add/",
]
for url in urls:
    try:
        m = resolve(url)
        print(f"  [OK]   {url:<50} -> {m.func.__module__}.{m.func.__name__}")
        print(f"         kwargs: {m.kwargs}")
    except Resolver404 as e:
        print(f"  [404]  {url:<50} -> Resolver404")

# ── D. Todas las URLs del admin con 'tecnic' ────────────────────────
header("D", "URLs del admin que contienen 'tecnic'")
found = []
def walk(patterns, prefix=""):
    for p in patterns:
        if hasattr(p, "url_patterns"):
            walk(p.url_patterns, prefix + str(p.pattern))
        else:
            full = prefix + str(p.pattern)
            if "tecnic" in full.lower():
                found.append(full)
                print(f"    {full}")
walk(get_resolver().url_patterns)
if not found:
    print("    (ninguna)  <-- esto confirma que el admin no expone TecnicaLectura")

# ── E. Passwords testest001-009 ─────────────────────────────────────
header("E", "PASSWORDS testest001-009")
bad = []
for i in range(1, 10):
    uname = f"testest{i:03d}"
    u = U.objects.filter(username=uname).first()
    if not u:
        print(f"  [MISS] {uname} no existe")
        continue
    if u.check_password("Test1234!"):
        print(f"  [OK]   {uname} password 'Test1234!' valido")
    else:
        print(f"  [BAD]  {uname} password DISTINTO (is_active={u.is_active})")
        bad.append(uname)
if bad:
    WARN.append(f"{len(bad)} usuarios con password distinto: {bad}")
    print(f"\n  Fix sugerido (copiar/pegar en shell):")
    print(f"    for u in U.objects.filter(username__in={bad!r}):")
    print(f"        u.set_password('Test1234!'); u.save()")
else:
    OK.append("Todos los testest001-009 con password correcto")

# ── F. Naive datetime en ProgresoUsuario ────────────────────────────
header("F", "NAIVE DATETIME en ProgresoUsuario.completado_en")
try:
    from core.models import ProgresoUsuario  # ajustar si vive en otro modulo
    field = ProgresoUsuario._meta.get_field("completado_en")
    print(f"  Campo:      {field}")
    print(f"  null={field.null}  blank={field.blank}")
    print(f"  auto_now={getattr(field, 'auto_now', None)}  auto_now_add={getattr(field, 'auto_now_add', None)}")
    print(f"  default:    {field.default}")
    print(f"  USE_TZ={getattr(settings, 'USE_TZ', None)}  TIME_ZONE={getattr(settings, 'TIME_ZONE', None)}")
    from django.db import connection
    with connection.cursor() as cur:
        cur.execute(f"SELECT COUNT(*) FROM {ProgresoUsuario._meta.db_table} WHERE completado_en IS NOT NULL")
        n = cur.fetchone()[0]
    print(f"  Registros con completado_en no nulo: {n}")
    if n > 0 and getattr(settings, "USE_TZ", False):
        WARN.append(f"ProgresoUsuario: {n} registros con completado_en; USE_TZ=True puede causar naive warnings")
    print("\n  Fix sugerido:")
    print("    from django.utils import timezone")
    print("    obj.completado_en = timezone.make_aware(datetime(...))  # o timezone.now()")
except Exception as e:
    print(f"  [WARN] No se pudo inspeccionar: {e}")
    WARN.append(f"ProgresoUsuario.completado_en: {e}")

# ── G. Admin site config ────────────────────────────────────────────
header("G", "ADMIN SITE config")
print(f"  admin.site.name: {admin.site.name!r}")
for p in get_resolver().url_patterns:
    if "admin" in str(p.pattern):
        print(f"  Ruta raiz admin: {p.pattern!r}")

# ── VEREDICTO ───────────────────────────────────────────────────────
print(); print("=" * 78); print("VEREDICTO DIAGNOSTICO"); print("=" * 78)
if OK:
    print(f"\nOK ({len(OK)}):"); [print(f"  [OK] {o}") for o in OK]
if WARN:
    print(f"\nWARN ({len(WARN)}):"); [print(f"  [??] {w}") for w in WARN]
if FAILS:
    print(f"\nFAIL ({len(FAILS)}):"); [print(f"  [!!] {f}") for f in FAILS]
    print(f"\n  *** {len(FAILS)} fallo(s) — revisar arriba ***")
    sys.exit(1)
else:
    print("\n  *** Diagnostico sin FAILs ***")