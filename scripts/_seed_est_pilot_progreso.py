"""_seed_est_pilot_progreso.py - Crea ProgresoUsuario inicial (inscripcion implicita) para est_pilot_001.
Idempotente. DRY-RUN por defecto. Con --apply ejecuta.
"""
import sys, os
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

from django.apps import apps
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

U = get_user_model()
APPLY = "--apply" in sys.argv
N_CURSOS = 5  # cuantos cursos queremos ver "activos"
N_COMPLETADAS = 2  # cuantas lecciones marcamos como completadas

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

Curso = apps.get_model("core", "Curso")
Modulo = apps.get_model("core", "Modulo")
Leccion = apps.get_model("core", "Leccion")
PU = apps.get_model("core", "ProgresoUsuario")

# ── A. Target ──
header("A", "Target")
target = U.objects.filter(username="est_pilot_001").first()
if not target:
    print("  [FAIL] est_pilot_001 no existe"); sys.exit(1)
print(f"  Usuario: {target.username} (id={target.id})")
print(f"  ProgresoUsuario actual: {PU.objects.filter(usuario=target).count()}")

# ── B. Cursos ya inscritos (via ProgresoUsuario) ──
header("B", "Cursos ya activos")
ya = list(
    PU.objects.filter(usuario=target)
    .values_list("leccion__modulo__curso__id", flat=True)
    .distinct()
)
print(f"  Cursos con progreso: {len(ya)}  -> {ya[:10]}")

# ── C. Elegir N cursos para "inscribir" ──
header("C", "Plan de inscripcion implicita")
cursos_publicados = list(
    Curso.objects.filter(estado="publicado").order_by("id")[:20]
)
if not cursos_publicados:
    cursos_publicados = list(Curso.objects.all().order_by("id")[:20])
print(f"  Cursos publicados disponibles: {len(cursos_publicados)}")

cursos_a_inscribir = [c for c in cursos_publicados if c.id not in ya][:N_CURSOS]
print(f"  Cursos a activar: {len(cursos_a_inscribir)}")
for c in cursos_a_inscribir:
    n_lecc = Leccion.objects.filter(modulo__curso=c).count()
    print(f"    + id={c.id:>3}  {c.titulo[:40]:<40}  lecciones={n_lecc}")

# ── D. ProgresoUsuario a crear ──
header("D", "ProgresoUsuario a crear")
a_crear = []  # (leccion, completado, puntaje)
for c in cursos_a_inscribir:
    lecciones = list(Leccion.objects.filter(modulo__curso=c).order_by("id"))
    if not lecciones:
        print(f"    [SKIP] Curso {c.id} sin lecciones")
        continue
    # Primera leccion: NO completada (para que aparezca en "tareas pendientes")
    a_crear.append((lecciones[0], False, 0))
    # Siguientes N_COMPLETADAS: completadas (para que sumen a "lecciones completadas")
    for lecc in lecciones[1:1+N_COMPLETADAS]:
        a_crear.append((lecc, True, 100))

print(f"  Total ProgresoUsuario a crear: {len(a_crear)}")
for lecc, comp, pt in a_crear[:15]:
    estado = "OK" if comp else "pend"
    print(f"    [{estado:>4}]  curso={lecc.modulo.curso_id:>3}  {lecc.titulo[:50]}")

# ── E. Apply ──
header("E", "Aplicar")
if not APPLY:
    print("  DRY-RUN. Nada se ha modificado.")
    print("  Ejecuta con --apply para crear los ProgresoUsuario.")
    sys.exit(0)

now = timezone.now()
with transaction.atomic():
    creados = 0
    for lecc, comp, pt in a_crear:
        _, created = PU.objects.get_or_create(
            usuario=target, leccion=lecc,
            defaults={
                "completado": comp,
                "puntaje_obtenido": pt,
                "intentos": 1,
                "tiempo_dedicado": 300 if comp else 0,
                "ultima_actividad": now,
                "completado_en": now if comp else None,
            }
        )
        creados += int(created)

    # Actualizar contador denormalizado Curso.estudiantes_inscritos
    for c in cursos_a_inscribir:
        n = (PU.objects.filter(leccion__modulo__curso=c)
             .values("usuario").distinct().count())
        Curso.objects.filter(id=c.id).update(estudiantes_inscritos=n)

    print(f"  [OK] ProgresoUsuario creados: {creados}")
    print(f"  Total ProgresoUsuario de {target.username}: {PU.objects.filter(usuario=target).count()}")
    print(f"  Cursos activos ahora: {PU.objects.filter(usuario=target).values('leccion__modulo__curso').distinct().count()}")

# ── F. Post-verificacion ──
header("F", "Post-verificacion /estudiante/")
from django.test import Client
import re
c = Client(); c.force_login(target)
r = c.get("/estudiante/")
html = r.content.decode("utf-8", errors="replace")
print(f"  HTTP: {r.status_code}  Bytes: {len(r.content)}")
for label, patron in [
    ("Cursos activos",    r"Cursos activos\s*[\(\s]*(\d+)"),
    ("Lecciones",         r"Lecciones[^\d]*(\d+)"),
    ("Tareas pendientes", r"Tareas pendientes\s*[\(\s]*(\d+)"),
    ("Logros",            r"Logros[^\d]*(\d+)"),
]:
    m = re.search(patron, html, re.I)
    print(f"  {label:<20} {m.group(1) if m else '?'}")

print("\n[OK] Seeding completado.")