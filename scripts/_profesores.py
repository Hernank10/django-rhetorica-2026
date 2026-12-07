"""_profesores.py - Reporte de profesores. Read-only."""
import os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
if "DJANGO_SETTINGS_MODULE" not in os.environ:
    os.environ["DJANGO_SETTINGS_MODULE"] = "django_retorica.settings.dev"
import django; django.setup()

from django.contrib.auth import get_user_model
from django.db.models import Count, Q
from django.apps import apps

U = get_user_model()
Curso = apps.get_model("core", "Curso")

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

# Detectar related_name de Curso.profesor_asignado
try:
    f = Curso._meta.get_field("profesor_asignado")
    related = f.remote_field.related_name or "curso_set"
except Exception:
    related = None

header("A", "RESUMEN")
profes_grupo = U.objects.filter(groups__name="Profesor")
profes_funcionales = U.objects.filter(
    Q(groups__name="Profesor") | Q(is_superuser=True),
    is_active=True
).distinct()

print(f"  Grupo 'Profesor':              {profes_grupo.count()}")
print(f"  Prefijo testprofe*:            {U.objects.filter(username__startswith='testprofe').count()}")
print(f"  Prefijo prof_*:                {U.objects.filter(username__startswith='prof_').count()}")
print(f"  Funcionales (grupo + super):   {profes_funcionales.count()}")
print(f"  Inactivos en grupo:            {profes_grupo.filter(is_active=False).count()}")

header("B", "PROFESORES DEL GRUPO 'Profesor'")
for u in profes_grupo.order_by("username"):
    n_cursos = 0
    if related:
        try:
            n_cursos = getattr(u, related).count()
        except Exception:
            pass
    email = u.email or "-"
    print(f"  {u.id:>4}  {u.username:<20}  active={int(u.is_active)}  super={int(u.is_superuser)}  cursos={n_cursos}  {email}")

header("C", "PREFIJO testprofe* (¿están en el grupo?)")
for u in U.objects.filter(username__startswith="testprofe").order_by("username"):
    en_grupo = u.groups.filter(name="Profesor").exists()
    print(f"  {u.id:>4}  {u.username:<20}  en_grupo_Profesor={en_grupo}")

header("D", "PREFIJO prof_* (¿están en el grupo?)")
for u in U.objects.filter(username__startswith="prof_").order_by("username"):
    en_grupo = u.groups.filter(name="Profesor").exists()
    print(f"  {u.id:>4}  {u.username:<20}  en_grupo_Profesor={en_grupo}")

header("E", "HUÉRFANOS: tienen prefijo pero NO están en grupo")
huerfanos = U.objects.filter(
    Q(username__startswith="testprofe") | Q(username__startswith="prof_")
).exclude(groups__name="Profesor")
print(f"  Total huérfanos: {huerfanos.count()}")
for u in huerfanos.order_by("username"):
    print(f"  {u.id:>4}  {u.username:<20}")

header("F", "SUPERUSUARIOS (también acceden al panel profesor)")
for u in U.objects.filter(is_superuser=True, is_active=True).order_by("username"):
    en_grupo = u.groups.filter(name="Profesor").exists()
    print(f"  {u.id:>4}  {u.username:<20}  en_grupo_Profesor={en_grupo}")

header("G", "PROFESORES CON CURSOS ASIGNADOS")
if related:
    for u in profes_funcionales.annotate(n=Count(related)).filter(n__gt=0).order_by("-n"):
        print(f"  {u.id:>4}  {u.username:<20}  cursos={u.n}")
else:
    print(f"  [SKIP] no se pudo detectar related_name de Curso.profesor_asignado")

header("H", "DETALLE: cursos de cada profesor (top 5 por profesor)")
for u in profes_funcionales.order_by("username"):
    cursos = Curso.objects.filter(profesor_asignado=u)[:5]
    if not cursos:
        continue
    print(f"\n  {u.username}:")
    for c in cursos:
        print(f"    id={c.id:>3}  {c.titulo[:55]}")