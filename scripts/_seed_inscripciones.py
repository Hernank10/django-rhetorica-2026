"""_seed_inscripciones.py - Inscribe al estudiante en cursos y crea progreso base.
Idempotente. DRY-RUN por defecto. Con --apply ejecuta.
"""
import sys, os, re
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

from django.apps import apps
from django.contrib.auth import get_user_model
from django.db import transaction

U = get_user_model()
APPLY = "--apply" in sys.argv

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

# ── A. Descubrir modelos ──
header("A", "Modelos disponibles")
modelos = {}
for name in ("Curso", "Modulo", "Leccion", "EvaluacionCurso", "Inscripcion",
             "ProgresoUsuario", "RespuestaLectura", "CertificacionObtenida"):
    try:
        modelos[name] = apps.get_model("core", name)
        print(f"  [OK] {name}")
    except LookupError:
        print(f"  [MISS] {name}")
        modelos[name] = None

Curso = modelos.get("Curso")
Inscripcion = modelos.get("Inscripcion")
if not Curso:
    print("  [FAIL] No existe modelo Curso — abortando"); sys.exit(1)
if not Inscripcion:
    print("\n  [FAIL] No existe modelo Inscripcion")
    print("  Modelos en 'core':", [m.__name__ for m in apps.get_app_config("core").get_models()])
    sys.exit(1)

# ── B. Detectar campo estudiante en Inscripcion (ANTES de usarlo) ──
header("B", "Deteccion de campo 'estudiante' en Inscripcion")
campos = [f.name for f in Inscripcion._meta.get_fields() if hasattr(f, "name")]
print(f"  Campos: {campos}")
campo_estudiante = None
for posible in ("estudiante", "user", "usuario", "alumno"):
    if posible in campos:
        campo_estudiante = posible
        break
if not campo_estudiante:
    print(f"  [FAIL] Ningun campo conocido. Abortando."); sys.exit(1)
print(f"  [OK] campo_estudiante = {campo_estudiante!r}")

# ── C. Target ──
header("C", "Estudiante target")
target = U.objects.filter(username="est_pilot_001").first()
if not target:
    print("  [FAIL] est_pilot_001 no existe"); sys.exit(1)
n_actual = Inscripcion.objects.filter(**{campo_estudiante: target}).count()
print(f"  Usuario: {target.username}")
print(f"  Inscripciones actuales: {n_actual}")

# ── D. Cursos + contenido ──
header("D", "Cursos y contenido")
Modulo = modelos.get("Modulo")
Leccion = modelos.get("Leccion")
EvaluacionCurso = modelos.get("EvaluacionCurso")
cursos = list(Curso.objects.all().order_by("id"))
print(f"  Total cursos: {len(cursos)}")
for c in cursos[:20]:
    n_mod = Modulo.objects.filter(curso=c).count() if Modulo else 0
    n_lecc = Leccion.objects.filter(modulo__curso=c).count() if Leccion else 0
    n_eval = EvaluacionCurso.objects.filter(curso=c).count() if EvaluacionCurso else 0
    nom = getattr(c, "nombre", getattr(c, "titulo", f"id={c.id}"))
    print(f"    id={c.id:>3}  {nom[:40]:<40}  mod={n_mod} lecc={n_lecc} eval={n_eval}")

# ── E. Plan (DRY-RUN) ──
header("E", "Plan de inscripcion")
a_inscribir = [c for c in cursos
               if not Inscripcion.objects.filter(**{campo_estudiante: target, "curso": c}).exists()]
print(f"  Cursos a inscribir: {len(a_inscribir)}")
for c in a_inscribir[:15]:
    print(f"    + {getattr(c, 'nombre', c.id)}")

# Aviso si alguno no tiene contenido
sin_mod = [c for c in a_inscribir
           if Modulo and Modulo.objects.filter(curso=c).count() == 0]
if sin_mod:
    print(f"  [WARN] {len(sin_mod)} curso(s) SIN modulos (inscribir es cosmetico):")
    for c in sin_mod[:10]:
        print(f"    - id={c.id} {getattr(c, 'nombre', '')[:40]}")

# ── F. Apply ──
header("F", "Aplicar")
if not APPLY:
    print("  DRY-RUN. Nada se ha modificado.")
    print("  Ejecuta con --apply para crear las inscripciones.")
    sys.exit(0)

with transaction.atomic():
    creadas = 0
    for c in a_inscribir:
        _, created = Inscripcion.objects.get_or_create(**{campo_estudiante: target, "curso": c})
        creadas += int(created)
    total = Inscripcion.objects.filter(**{campo_estudiante: target}).count()
    print(f"  [OK] Inscripciones creadas: {creadas}  (total: {total})")

# ── G. Post-verificacion ──
header("G", "Post-verificacion /estudiante/")
from django.test import Client
c = Client(); c.force_login(target)
r = c.get("/estudiante/")
html = r.content.decode("utf-8", errors="replace")
print(f"  HTTP: {r.status_code}  Bytes: {len(r.content)}")
print(f"  'Cursos activos' visible: {'OK' if 'Cursos activos' in html else '?'}")
m = re.search(r"Tareas pendientes\s*[\(\s]*(\d+)", html, re.I)
print(f"  Tareas pendientes en HTML: {m.group(1) if m else 'no encontrado'}")
print("\n[OK] Script completado.")