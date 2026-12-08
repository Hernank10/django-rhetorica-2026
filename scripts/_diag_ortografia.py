# scripts/_diag_ortografia.py
# Diagnóstico de Course 15 "Ortografía": módulos, lecciones, evaluaciones.
# Solo lectura.

import os, sys, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.apps import apps

Curso            = apps.get_model("core", "Curso")
Modulo           = apps.get_model("core", "Modulo")
Leccion          = apps.get_model("core", "Leccion")
EvaluacionCurso  = apps.get_model("core", "EvaluacionCurso")
PreguntaEvaluacion = apps.get_model("core", "PreguntaEvaluacion")

CURSO_ID = 15


def main():
    c = Curso.objects.get(id=CURSO_ID)
    print("=" * 70)
    print(f"CURSO {c.id}: {c.titulo}")
    print(f"  nivel={c.nivel}  estado={c.estado}  duracion={c.duracion_estimada}  puntos={c.puntos_totales}")
    print(f"  descripción: {c.descripcion}")
    print("=" * 70)

    mods = Modulo.objects.filter(curso=c).order_by("orden")
    print(f"\nMÓDULOS ({mods.count()}):")
    for m in mods:
        lecs = Leccion.objects.filter(modulo=m).order_by("orden")
        print(f"\n  [orden={m.orden}] id={m.id} '{m.titulo}'")
        print(f"    descripción: {m.descripcion or '(vacía)'}")
        print(f"    lecciones ({lecs.count()}):")
        for l in lecs:
            print(f"      [{l.orden}] id={l.id} '{l.titulo}' (tipo={l.tipo}, dur={l.duracion_estimada}, pts={l.puntos})")
            if l.contenido:
                print(f"           contenido: {l.contenido[:80]}...")
            print(f"           ejM2M: {l.ejercicios_relacionados.count()}  tecM2M: {l.tecnicas_relacionadas.count()}")

    evals = EvaluacionCurso.objects.filter(curso=c).order_by("id")
    print(f"\nEVALUACIONES ({evals.count()}):")
    for ev in evals:
        n = PreguntaEvaluacion.objects.filter(evaluacion=ev).count()
        print(f"  id={ev.id}  tipo={ev.tipo:<12}  '{ev.titulo}'  (preguntas={n})")


if __name__ == "__main__":
    main()