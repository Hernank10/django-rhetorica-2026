import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
from django.urls import get_resolver, URLPattern, URLResolver

print("=" * 80)
print("  DIAGNOSTICO: LECTURA EN PANEL DEL PROFESOR")
print("=" * 80)

# 1. ¿Qué URLs existen?
print("\n[1] URLs registradas que contienen 'lectura' o 'profesor':")
def walk(patterns, prefix=""):
    for p in patterns:
        if isinstance(p, URLResolver):
            walk(p.url_patterns, prefix + str(p.pattern))
        elif isinstance(p, URLPattern):
            full = prefix + str(p.pattern)
            if "lectura" in full or "profesor" in full:
                print(f"  {full}  ->  {p.callback.__module__}.{p.callback.__name__}")
walk(get_resolver().url_patterns)

# 2. ¿Qué vistas tiene el panel del profesor?
print("\n[2] Modelos del panel del profesor:")
for model_name in ["Curso", "Modulo", "Leccion", "Evaluacion", "Certificacion"]:
    try:
        m = apps.get_model("core", model_name)
        print(f"  {model_name}: {m.objects.count()} registros")
    except LookupError:
        print(f"  {model_name}: NO EXISTE")

# 3. ¿Existe un modelo Texto/EjercicioLectura?
print("\n[3] Modelos de lectura:")
for model_name in ["Texto", "EjercicioLectura", "TecnicaLectura"]:
    try:
        m = apps.get_model("core", model_name)
        print(f"  {model_name}: {m.objects.count()} registros")
    except LookupError:
        print(f"  {model_name}: NO EXISTE")

# 4. ¿Qué permisos tiene el grupo Profesor?
print("\n[4] Permisos del grupo 'Profesor':")
from django.contrib.auth.models import Group, Permission
try:
    g = Group.objects.get(name="Profesor")
    perms = g.permissions.all()
    print(f"  Total permisos: {perms.count()}")
    for p in perms:
        if "lectura" in p.codename or "texto" in p.codename or "ejercicio" in p.codename:
            print(f"    - {p.codename} ({p.content_type.app_label}.{p.content_type.model})")
except Group.DoesNotExist:
    print("  Grupo 'Profesor' NO EXISTE")

# 5. ¿Qué puede hacer el profesor en /admin/?
print("\n[5] ¿Profesor es staff? (para entrar en /admin/):")
from django.contrib.auth import get_user_model
User = get_user_model()
profs = User.objects.filter(groups__name="Profesor")
for u in profs[:5]:
    print(f"  {u.username}: is_staff={u.is_staff}, is_superuser={u.is_superuser}")

# 6. ¿Hay templates de edición de textos?
print("\n[6] Templates que mencionan 'lectura':")
from pathlib import Path as P
tpl_dir = ROOT / "core" / "templates" / "core"
if tpl_dir.exists():
    for f in tpl_dir.rglob("*.html"):
        if "lectura" in f.name.lower() or "texto" in f.name.lower():
            print(f"  {f.relative_to(ROOT)}")
else:
    print("  No se encuentra core/templates/core")

# 7. ¿Hay vistas de edición en el panel del profesor?
print("\n[7] Vistas con 'editar' o 'create' en el panel del profesor:")
from django.urls import reverse
for name in ["profesor_dashboard", "profesor_cursos", "profesor_curso_editar", "lectura_lista", "lectura_editar", "texto_editar"]:
    try:
        url = reverse(name)
        print(f"  {name}: {url}")
    except Exception as e:
        print(f"  {name}: NO EXISTE ({type(e).__name__})")

print("\n" + "=" * 80)
print("  FIN DEL DIAGNOSTICO")
print("=" * 80)