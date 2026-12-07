# scripts/_clean_m2m_lecciones.py
# Limpia los M2M basura de las 12 lecciones del Curso 25 (módulos 1-3)
# y elimina la evaluación huérfana "¿Cómo aprovechar los recursos?".
# Idempotente.
# Uso:
#   python scripts\_clean_m2m_lecciones.py           # dry-run
#   python scripts\_clean_m2m_lecciones.py --apply   # aplica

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

Curso           = apps.get_model("core", "Curso")
Leccion         = apps.get_model("core", "Leccion")
EvaluacionCurso = apps.get_model("core", "EvaluacionCurso")

CURSO_ID = 25


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== CLEAN M2M CURSO 25  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

    curso = Curso.objects.get(id=CURSO_ID)
    print(f"Curso: {curso.id} - {curso.titulo}\n")

    stats = {"lec_clean": 0, "ej_unlinked": 0, "tec_unlinked": 0, "eval_deleted": 0}

    try:
        with transaction.atomic():
            # 1) Limpiar M2M de todas las lecciones del curso 25
            for l in Leccion.objects.filter(modulo__curso=curso).order_by("modulo__orden", "orden"):
                n_ej = l.ejercicios_relacionados.count()
                n_tec = l.tecnicas_relacionadas.count()
                if n_ej or n_tec:
                    print(f"[LEC] id={l.id:>3} '{l.titulo[:45]:<45}'  ej={n_ej}  tec={n_tec}")
                    stats["ej_unlinked"] += n_ej
                    stats["tec_unlinked"] += n_tec
                    l.ejercicios_relacionados.clear()
                    l.tecnicas_relacionadas.clear()
                    stats["lec_clean"] += 1
                else:
                    print(f"[OK ] id={l.id:>3} '{l.titulo[:45]:<45}'  (ya limpia)")

            # 2) Eliminar evaluación huérfana "¿Cómo aprovechar los recursos?"
            print("\n--- Evaluaciones ---")
            evals = EvaluacionCurso.objects.filter(
                curso=curso, titulo__icontains="aprovechar los recursos"
            )
            for ev in evals:
                n_preg = ev.preguntas.count()
                if n_preg == 0:
                    print(f"[DEL] id={ev.id} '{ev.titulo}' (0 preguntas)")
                    ev.delete()
                    stats["eval_deleted"] += 1
                else:
                    print(f"[KEEP] id={ev.id} '{ev.titulo}' ({n_preg} preguntas)")

            # 3) Reporte de evaluaciones restantes
            print("\nEvaluaciones restantes en Curso 25:")
            for ev in EvaluacionCurso.objects.filter(curso=curso):
                print(f"  id={ev.id} tipo={ev.tipo} '{ev.titulo}' ({ev.preguntas.count()} preguntas)")

            if not aplicar:
                transaction.set_rollback(True)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        raise

    print("\n" + "=" * 70)
    print("RESUMEN")
    print("=" * 70)
    print(f"  Lecciones limpiadas:      {stats['lec_clean']}")
    print(f"  Ejercicios desenlazados:  {stats['ej_unlinked']}")
    print(f"  Técnicas desenlazadas:    {stats['tec_unlinked']}")
    print(f"  Evaluaciones eliminadas:  {stats['eval_deleted']}")
    if not aplicar:
        print("\n[DRY-RUN] Transacción revertida. Ejecuta con --apply para persistir.")


if __name__ == "__main__":
    run()