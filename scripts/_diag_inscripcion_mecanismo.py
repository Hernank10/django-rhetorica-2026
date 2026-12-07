"""_diag_inscripcion_mecanismo.py - Descubre cómo se representa la inscripción HOY."""
import sys, os, re, inspect
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

from django.apps import apps
from django.contrib.auth import get_user_model
from django.db.models import ForeignKey, ManyToManyField
from pathlib import Path

U = get_user_model()
def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

# ── A. Curso: ¿tiene M2M a User? ──
header("A", "Curso._meta")
Curso = apps.get_model("core", "Curso")
for f in Curso._meta.get_fields():
    if hasattr(f, "name"):
        tipo = type(f).__name__
        extra = ""
        if isinstance(f, ManyToManyField):
            extra = f"  -> M2M({f.related_model.__name__})"
        elif isinstance(f, ForeignKey):
            extra = f"  -> FK({f.related_model.__name__})"
        print(f"  {tipo:<18} {f.name}{extra}")

# ── B. ProgresoUsuario: ¿tiene FK a Curso? ──
header("B", "ProgresoUsuario._meta")
PU = apps.get_model("core", "ProgresoUsuario")
for f in PU._meta.get_fields():
    if hasattr(f, "name"):
        tipo = type(f).__name__
        extra = f"  -> FK({f.related_model.__name__})" if isinstance(f, ForeignKey) else ""
        print(f"  {tipo:<18} {f.name}{extra}")

# ── C. Vistas del dashboard: ¿qué consulta? ──
header("C", "Vista dashboard_estudiante - queries de cursos")
vp = Path("core/views_estudiante.py")
if vp.exists():
    txt = vp.read_text(encoding="utf-8")
    # Buscar la función
    m = re.search(r"def dashboard\([^)]*\):(.*?)(?=\ndef |\Z)", txt, re.S)
    if m:
        cuerpo = m.group(1)
        # Líneas con Curso / ProgresoUsuario / .filter
        for i, line in enumerate(cuerpo.split("\n"), 1):
            if any(k in line for k in ("Curso", "ProgresoUsuario", "Inscripcion", "inscri", "filter", "annotate")):
                print(f"    {line.strip()[:100]}")
    else:
        print("  [WARN] No se encontró 'def dashboard('")
else:
    print(f"  [FAIL] {vp} no existe")

# ── D. Grep por 'inscri|matricul|enroll' en todo el código ──
header("D", "Grep 'inscri|matricul|enroll|estudiantes.add'")
patron = re.compile(r"inscri|matricul|enroll|estudiantes\.add", re.I)
hits = 0
for py in Path("core").rglob("*.py"):
    if "migrations" in str(py) or py.name.startswith("test_"):
        continue
    for i, line in enumerate(py.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        if patron.search(line) and not line.strip().startswith("#"):
            print(f"  {py.relative_to('.')}:{i}: {line.strip()[:100]}")
            hits += 1
            if hits >= 15: break
    if hits >= 15: break
if hits == 0:
    print("  (ninguno)")

# ── E. Contenido real: ¿hay módulos/lecciones/evaluaciones? ──
header("E", "Contenido real")
for name in ("Curso", "Modulo", "Leccion", "EvaluacionCurso", "ProgresoUsuario"):
    M = apps.get_model("core", name)
    print(f"  {name:<20} {M.objects.count()}")

print()
print("  Cursos:")
for c in Curso.objects.all()[:20]:
    n_mod = apps.get_model("core", "Modulo").objects.filter(curso=c).count()
    n_lecc = apps.get_model("core", "Leccion").objects.filter(modulo__curso=c).count()
    n_eval = apps.get_model("core", "EvaluacionCurso").objects.filter(curso=c).count()
    nom = getattr(c, "nombre", getattr(c, "titulo", f"id={c.id}"))
    print(f"    id={c.id:>3}  {nom[:40]:<40}  mod={n_mod} lecc={n_lecc} eval={n_eval}")

# ── F. Veredicto ──
header("F", "Como se inscribe HOY un estudiante")
tiene_m2m_est = any(
    isinstance(f, ManyToManyField) and f.related_model == U
    for f in Curso._meta.get_fields() if hasattr(f, "name")
)
tiene_fk_curso_en_pu = any(
    isinstance(f, ForeignKey) and f.related_model == Curso
    for f in PU._meta.get_fields() if hasattr(f, "name")
)
if tiene_m2m_est:
    print("  Mecanismo: Curso.estudiantes (M2M a User)")
    print("  Fix: `curso.estudiantes.add(user)` para inscribir")
elif tiene_fk_curso_en_pu:
    print("  Mecanismo: ProgresoUsuario.curso (FK) — inscripción implícita")
    print("  Fix: crear ProgresoUsuario(usuario=u, curso=c, leccion=primera) por curso")
else:
    print("  NO HAY mecanismo de inscripción en el schema.")
    print("  Fix: crear migración `Inscripcion(estudiante, curso, fecha)`.")