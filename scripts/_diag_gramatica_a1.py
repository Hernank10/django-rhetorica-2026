# scripts/_diag_gramatica_a1.py
# Diagnóstico v2: técnicas gramaticales A1, estructura de payload, cursos existentes.
import os, sys, json
from pathlib import Path
from collections import Counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.apps import apps

Curso               = apps.get_model("core", "Curso")
Modulo              = apps.get_model("core", "Modulo")
Leccion             = apps.get_model("core", "Leccion")
TecnicaGramatical   = apps.get_model("core", "TecnicaGramatical")
EjercicioGramatical = apps.get_model("core", "EjercicioGramatical")
EvaluacionCurso     = apps.get_model("core", "EvaluacionCurso")
PreguntaEvaluacion  = apps.get_model("core", "PreguntaEvaluacion")


def rango(qs, field):
    vals = list(qs.values_list(field, flat=True))
    if not vals:
        return "(vacío)"
    return f"min={min(vals)}  max={max(vals)}  n={len(vals)}"


def main():
    print("=" * 90)
    print("  DIAGNÓSTICO v2 — GRAMÁTICA A1")
    print("=" * 90)

    # 1) Técnicas por módulo/nivel
    print("\n=== TÉCNICAS GRAMATICALES POR MÓDULO/NIVEL ===")
    combos = TecnicaGramatical.objects.values("modulo", "nivel").annotate(
        # annotate no soporta Count sin importar; usamos contador manual
    )
    c = Counter(TecnicaGramatical.objects.values_list("modulo", "nivel"))
    for (mod, niv), n in sorted(c.items(), key=lambda x: (x[0][0] or "", x[0][1] or "")):
        print(f"  modulo={mod or '?':<12} nivel={niv or '?':<12}  n={n}")

    # 2) Técnicas A1 (modulo='a1')
    print("\n=== TÉCNICAS CON modulo='a1' ===")
    qs_a1 = TecnicaGramatical.objects.filter(modulo="a1").order_by("numero", "id")
    print(f"  Total: {qs_a1.count()}")
    print(f"  Rango de numero: {rango(qs_a1, 'numero')}")
    print("  Muestra (primeras 5):")
    for t in qs_a1[:5]:
        print(f"    id={t.id:>4}  nº={t.numero:>4}  bloque={t.bloque}  nivel={t.nivel}  {t.titulo[:60]}")

    # 3) Técnicas con modulo='gramatica' (por si el curso A1 debe usar estas)
    print("\n=== TÉCNICAS CON modulo='gramatica' ===")
    qs_gr = TecnicaGramatical.objects.filter(modulo="gramatica").order_by("numero", "id")
    print(f"  Total: {qs_gr.count()}")
    print(f"  Rango de numero: {rango(qs_gr, 'numero')}")
    print("  Muestra (primeras 5):")
    for t in qs_gr[:5]:
        print(f"    id={t.id:>4}  nº={t.numero:>4}  bloque={t.bloque}  nivel={t.nivel}  {t.titulo[:60]}")

    # 4) Estructura de payload de un EjercicioGramatical existente
    print("\n=== ESTRUCTURA DE payload (EjercicioGramatical) ===")
    ej = EjercicioGramatical.objects.order_by("id").first()
    if ej:
        print(f"  Ejemplo id={ej.id}  tecnica_id={ej.tecnica_id}  tipo={ej.tipo}  orden={ej.orden}")
        print(f"  Claves del payload: {list(ej.payload.keys()) if isinstance(ej.payload, dict) else type(ej.payload)}")
        print("  Payload completo (primeros 800 chars):")
        print("  " + json.dumps(ej.payload, ensure_ascii=False, indent=2)[:800])
    else:
        print("  (no hay EjercicioGramatical)")

    # 5) Estructura de PreguntaEvaluacion
    print("\n=== ESTRUCTURA DE PreguntaEvaluacion ===")
    pr = PreguntaEvaluacion.objects.order_by("id").first()
    if pr:
        print(f"  Ejemplo id={pr.id}  evaluacion_id={pr.evaluacion_id}  tipo={pr.tipo!r}")
        print(f"  enunciado: {(pr.enunciado or '')[:100]}")
        print(f"  opciones: {pr.opciones}")
        print(f"  respuesta_correcta: {pr.respuesta_correcta!r}")
        print(f"  puntaje: {pr.puntaje}  orden: {pr.orden}")
    else:
        print("  (no hay PreguntaEvaluacion)")

    # 6) EvaluacionesCurso de ejemplo
    print("\n=== EVALUACIONES DE CURSO (muestra) ===")
    for ev in EvaluacionCurso.objects.order_by("id")[:5]:
        print(f"  id={ev.id:>3}  curso_id={ev.curso_id:>3}  tipo={ev.tipo!r:<14}  titulo={ev.titulo[:50]}")

    # 7) Cursos existentes con "gram" en el título
    print("\n=== CURSOS RELACIONADOS CON GRAMÁTICA ===")
    for c in Curso.objects.filter(titulo__icontains="gram").order_by("id"):
        print(f"  id={c.id:>3}  nivel={c.nivel:<12}  estado={c.estado:<10}  {c.titulo}")

    print("\n" + "=" * 90)
    print("  FIN DEL DIAGNÓSTICO v2")
    print("=" * 90)


if __name__ == "__main__":
    main()