# scripts/_dump_solo_nuevos_a1.py
# Exporta SOLO los objetos nuevos del bloque Gramática A1 del Curso 25.
# Evita conflictos de PK al desplegar en Render.
# Uso: python scripts\_dump_solo_nuevos_a1.py

import os, sys, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.core import serializers
from django.apps import apps

Modulo              = apps.get_model("core", "Modulo")
Leccion             = apps.get_model("core", "Leccion")
TecnicaGramatical   = apps.get_model("core", "TecnicaGramatical")
EjercicioGramatical = apps.get_model("core", "EjercicioGramatical")
EvaluacionCurso     = apps.get_model("core", "EvaluacionCurso")
PreguntaEvaluacion  = apps.get_model("core", "PreguntaEvaluacion")

# Filtros exactos de "solo lo nuevo"
tecnicas    = list(TecnicaGramatical.objects.filter(numero__gte=901, numero__lte=917).order_by("numero"))
ejercicios  = list(EjercicioGramatical.objects.filter(tecnica__numero__gte=901, tecnica__numero__lte=917).order_by("tecnica__numero", "orden"))
modulos     = list(Modulo.objects.filter(curso_id=25, orden__gte=4).order_by("orden"))
lecciones   = list(Leccion.objects.filter(modulo__curso_id=25, modulo__orden__gte=4).order_by("modulo__orden", "orden"))
evaluaciones= list(EvaluacionCurso.objects.filter(curso_id=25, tipo="final").order_by("id"))
preguntas   = list(PreguntaEvaluacion.objects.filter(evaluacion__in=evaluaciones).order_by("evaluacion_id", "orden"))

# ORDEN: dependencias primero (técnicas → ejercicios; módulos → lecciones; evaluación → preguntas)
objetos = tecnicas + ejercicios + modulos + lecciones + evaluaciones + preguntas

print("Objetos a exportar:")
print(f"  Técnicas:    {len(tecnicas)}")
print(f"  Ejercicios:  {len(ejercicios)}")
print(f"  Módulos:     {len(modulos)}")
print(f"  Lecciones:   {len(lecciones)}")
print(f"  Evaluaciones:{len(evaluaciones)}")
print(f"  Preguntas:   {len(preguntas)}")
print(f"  TOTAL:       {len(objetos)}")

data = json.loads(serializers.serialize(
    "json", objetos, indent=2,
    use_natural_foreign_keys=True,
    use_natural_primary_keys=True,
))

out = ROOT / "fixtures" / "curso25_gramatica_a1.json"
out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\n[OK] Escrito: {out}")
print(f"     Tamaño: {out.stat().st_size / 1024:.1f} KB")