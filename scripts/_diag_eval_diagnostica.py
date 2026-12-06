# scripts/_diag_eval_diagnostica.py
# Muestra el contenido de la evaluación diagnóstica del Curso 25.
# Solo lectura.

import os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.apps import apps

EvaluacionCurso    = apps.get_model("core", "EvaluacionCurso")
PreguntaEvaluacion = apps.get_model("core", "PreguntaEvaluacion")

EVAL_ID = 97

ev = EvaluacionCurso.objects.get(id=EVAL_ID)
print(f"Evaluación: id={ev.id}")
print(f"  título:      {ev.titulo}")
print(f"  descripción: {ev.descripcion or '(vacía)'}")
print(f"  tipo:        {ev.tipo}")
print(f"  curso:       {ev.curso_id} - {ev.curso.titulo}")
print(f"  modulo:      {ev.modulo_id}")
print(f"  tiempo:      {ev.tiempo_limite} min")
print(f"  puntaje:     {ev.puntaje_maximo}")
print(f"  intentos:    {ev.intentos_permitidos}")
print(f"  preguntas:   {ev.preguntas.count()}")
print()

for p in ev.preguntas.order_by("orden"):
    print(f"  [{p.orden}] id={p.id}  tipo={p.tipo}  puntaje={p.puntaje}")
    print(f"        enunciado: {p.enunciado}")
    print(f"        opciones:  {p.opciones}")
    print(f"        correcta:  {p.respuesta_correcta}")
    print()