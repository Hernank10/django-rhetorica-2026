# scripts/_inspect_curso25_tipo1.py
# Inspección de solo lectura:
#  1) estructura actual del Curso id=25
#  2) payload real de EjercicioGramatical con tipo=1
#  3) máximo numero de TecnicaGramatical (para no colisionar)
# Uso: python scripts\_inspect_curso25_tipo1.py

import os, sys, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.apps import apps
from django.db.models import Max

Curso              = apps.get_model("core", "Curso")
Modulo             = apps.get_model("core", "Modulo")
Leccion            = apps.get_model("core", "Leccion")
TecnicaGramatical  = apps.get_model("core", "TecnicaGramatical")
EjercicioGramatical= apps.get_model("core", "EjercicioGramatical")
EvaluacionCurso    = apps.get_model("core", "EvaluacionCurso")
PreguntaEvaluacion = apps.get_model("core", "PreguntaEvaluacion")

CURSO_ID = 25


def seccion(t):
    print("\n" + "=" * 80)
    print(t)
    print("=" * 80)


def inspect_curso():
    seccion(f"1) CURSO id={CURSO_ID}")
    try:
        c = Curso.objects.get(id=CURSO_ID)
    except Curso.DoesNotExist:
        print(f"  [ERROR] Curso id={CURSO_ID} no existe")
        return None
    print(f"  titulo:      {c.titulo}")
    print(f"  slug:        {c.slug}")
    print(f"  nivel:       {c.nivel}")
    print(f"  estado:      {c.estado}")
    print(f"  descripcion: {(c.descripcion or '')[:140]}")
    print(f"  objetivo:    {(c.objetivo or '')[:140]}")

    mods = Modulo.objects.filter(curso=c).order_by("orden", "id")
    print(f"\n  MÓDULOS ({mods.count()}):")
    for m in mods:
        lecs = Leccion.objects.filter(modulo=m).order_by("orden", "id")
        print(f"    [orden={m.orden:>2}] id={m.id:>3} | {m.titulo}")
        for l in lecs:
            print(f"        - [orden={l.orden:>2}] {l.titulo}  (tipo={l.tipo}, dur={l.duracion_estimada}, pts={l.puntos})")

    evals = EvaluacionCurso.objects.filter(curso=c).order_by("id")
    print(f"\n  EVALUACIONES ({evals.count()}):")
    for ev in evals:
        n = PreguntaEvaluacion.objects.filter(evaluacion=ev).count()
        print(f"    id={ev.id:>3} | tipo={ev.tipo:<12} | {ev.titulo[:60]}  (preguntas={n})")

    max_orden = Modulo.objects.filter(curso=c).aggregate(Max("orden"))["orden__max"] or 0
    print(f"\n  >> MAX orden de módulo en curso {CURSO_ID}: {max_orden}")
    print(f"  >> PRÓXIMO orden disponible: {max_orden + 1}")
    return c


def inspect_tipo1():
    seccion("2) EJERCICIOS GRAMATICALES tipo=1 (payload real)")
    qs = EjercicioGramatical.objects.filter(tipo=1).order_by("id")[:3]
    if not qs.exists():
        print("  [WARN] No hay NINGÚN EjercicioGramatical con tipo=1 en la BD.")
        print("         Habrá que inferir la estructura del payload o crearla nosotros.")
        print("         Revisar el modelo o la vista para saber qué claves espera.")
        return
    for ej in qs:
        print(f"\n  id={ej.id}  tecnica_id={ej.tecnica_id}  orden={ej.orden}  tipo={ej.tipo}")
        p = ej.payload if isinstance(ej.payload, dict) else {}
        print(f"  claves del payload: {list(p.keys())}")
        print("  payload completo:")
        print("  " + json.dumps(p, ensure_ascii=False, indent=2).replace("\n", "\n  ")[:900])


def inspect_tipo_2_5():
    seccion("2b) EJERCICIOS tipo=2..5 (para comparar estructura por tipo)")
    for t in (2, 3, 4, 5):
        ej = EjercicioGramatical.objects.filter(tipo=t).order_by("id").first()
        if not ej:
            print(f"  tipo={t}: (ninguno)")
            continue
        p = ej.payload if isinstance(ej.payload, dict) else {}
        print(f"  tipo={t}  id={ej.id}  claves={list(p.keys())}")


def inspect_numeros():
    seccion("3) RANGOS DE numero EN TecnicaGramatical")
    max_num = TecnicaGramatical.objects.aggregate(Max("numero"))["numero__max"] or 0
    print(f"  MAX numero global: {max_num}")
    print(f"  PRÓXIMO libre:     {max_num + 1}")
    print("\n  Rangos por modulo:")
    for mod in ["gramatica", "a1", "a2", "b1", "b2", "c1", "c2", "generativa"]:
        qs = TecnicaGramatical.objects.filter(modulo=mod)
        if not qs.exists():
            continue
        mn = qs.aggregate(Max("numero"))["numero__max"]
        mnmin = qs.order_by("numero").values_list("numero", flat=True).first()
        print(f"    modulo={mod:<11} n={qs.count():>3}  numero∈[{mnmin}..{mn}]")


def main():
    inspect_curso()
    inspect_tipo1()
    inspect_tipo_2_5()
    inspect_numeros()
    print("\n" + "=" * 80)
    print("FIN DE LA INSPECCIÓN")
    print("=" * 80)


if __name__ == "__main__":
    main()