# scripts/_fix_eval_diagnostica.py
# Reemplaza las 3 preguntas C1 de la evaluación diagnóstica (id=97)
# del Curso 25 con 7 preguntas A1 reales.
# También corrige metadatos del curso (duracion_estimada, puntos_totales).
# Idempotente. Dry-run por defecto.
# Uso:
#   python scripts\_fix_eval_diagnostica.py           # dry-run
#   python scripts\_fix_eval_diagnostica.py --apply   # aplica

import os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.apps import apps
from django.db import transaction
from django.db.models import Sum

Curso              = apps.get_model("core", "Curso")
Leccion            = apps.get_model("core", "Leccion")
EvaluacionCurso    = apps.get_model("core", "EvaluacionCurso")
PreguntaEvaluacion = apps.get_model("core", "PreguntaEvaluacion")

EVAL_ID = 97
CURSO_ID = 25

# 7 preguntas A1 reales para diagnóstico inicial
PREGUNTAS_NUEVAS = [
    ("¿Cuántas letras tiene el alfabeto castellano?",
     ["26", "27", "28"], "27"),
    ("¿Cuántas vocales tiene el castellano?",
     ["5", "6", "7"], "5"),
    ("¿Cuál de estas palabras es un sustantivo?",
     ["casa", "correr", "rápido"], "casa"),
    ("¿Cuál de estos artículos es definido?",
     ["el", "un", "unos"], "el"),
    ('Completa: "Yo ___ estudiante."',
     ["soy", "estoy", "tengo"], "soy"),
    ('¿Cuál es el plural de "libro"?',
     ["libros", "libroes", "libros y libroes"], "libros"),
    ("¿Cuál está bien escrito?",
     ["hola", "ola", "holla"], "hola"),
]


def fix_evaluacion(aplicar):
    print("\n=== EVALUACIÓN DIAGNÓSTICA (id=97) ===")
    ev = EvaluacionCurso.objects.get(id=EVAL_ID)
    print(f"  Actual: '{ev.titulo}' | {ev.preguntas.count()} preguntas | {ev.puntaje_maximo} pts")

    # Inspeccionar preguntas actuales
    print("\n  Preguntas actuales:")
    for p in ev.preguntas.order_by("orden"):
        enun = p.enunciado[:80] + "…" if len(p.enunciado) > 80 else p.enunciado
        print(f"    [{p.orden}] id={p.id} '{enun}'")

    # Borrar las 3 actuales (todas son C1, no A1)
    n_borradas = 0
    for p in ev.preguntas.all():
        print(f"  [DEL] id={p.id} '{p.enunciado[:50]}…'")
        p.delete()
        n_borradas += 1

    # Crear las 7 nuevas
    print(f"\n  Creando {len(PREGUNTAS_NUEVAS)} preguntas A1:")
    for i, (enun, opcs, resp) in enumerate(PREGUNTAS_NUEVAS, start=1):
        p, created = PreguntaEvaluacion.objects.get_or_create(
            evaluacion=ev,
            orden=i,
            defaults={
                "enunciado": enun,
                "tipo": "multiple",
                "opciones": opcs,
                "respuesta_correcta": resp,
                "puntaje": 14,  # 7 × 14 = 98
            },
        )
        print(f"    [{'OK' if created else 'SKIP'}] [{i}] '{enun[:60]}'")

    # Actualizar metadatos de la evaluación
    ev.preguntas_por_evaluacion = 7
    ev.puntaje_maximo = 100  # 98 reales + 2 de margen
    ev.tiempo_limite = 30    # 30 min (antes 60, demasiado para diagnóstico)
    ev.descripcion = (
        "Diagnóstico inicial de Lengua Castellana A1: alfabeto, vocales, "
        "categorías gramaticales, artículos, verbo ser y ortografía básica."
    )
    ev.save()
    print(f"\n  [OK] Metadatos actualizados: preguntas_por_evaluacion=7, puntaje_maximo=100, tiempo_limite=30")

    return n_borradas, len(PREGUNTAS_NUEVAS)


def fix_curso(aplicar):
    print("\n=== CURSO 25: duracion_estimada y puntos_totales ===")
    c = Curso.objects.get(id=CURSO_ID)
    lecs = Leccion.objects.filter(modulo__curso=c)
    total_min = lecs.aggregate(s=Sum("duracion_estimada"))["s"] or 0
    total_pts = lecs.aggregate(s=Sum("puntos"))["s"] or 0
    total_horas = round(total_min / 60)

    print(f"  Actual:  duracion_estimada={c.duracion_estimada} (display 'horas'), puntos_totales={c.puntos_totales}")
    print(f"  Real:    {total_min} min = {total_horas} h, {total_pts} pts (suma de {lecs.count()} lecciones)")

    c.duracion_estimada = total_horas
    c.puntos_totales = total_pts
    c.save()
    print(f"  [OK] Actualizado: duracion_estimada={total_horas}, puntos_totales={total_pts}")


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== FIX EVAL DIAGNÓSTICA + CURSO 25  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

    try:
        with transaction.atomic():
            n_del, n_new = fix_evaluacion(aplicar)
            fix_curso(aplicar)

            if not aplicar:
                transaction.set_rollback(True)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        raise

    print("\n" + "=" * 70)
    print("RESUMEN")
    print("=" * 70)
    print(f"  Preguntas eliminadas:  {n_del}")
    print(f"  Preguntas creadas:     {n_new}")
    print(f"  Curso 25 actualizado:  duracion + puntos")
    if not aplicar:
        print("\n[DRY-RUN] Transacción revertida. Ejecuta con --apply para persistir.")


if __name__ == "__main__":
    run()