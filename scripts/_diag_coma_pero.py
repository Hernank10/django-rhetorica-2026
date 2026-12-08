# scripts/_diag_coma_pero.py
# Diagnóstico del ejercicio "Coma antes de 'pero'" que causó SKIP inesperado.

import os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.apps import apps

EjercicioLinguistico = apps.get_model("core", "EjercicioLinguistico")

TITULO = "Coma antes de 'pero'"

qs = EjercicioLinguistico.objects.filter(titulo=TITULO)
print(f"Encontrados: {qs.count()} ejercicios con titulo='{TITULO}'\n")

for e in qs:
    print(f"--- id={e.id} ---")
    print(f"  categoria: {e.categoria}")
    print(f"  tipo:      {e.tipo}")
    print(f"  nivel:     {e.nivel}")
    print(f"  puntos:    {e.puntos}")
    print(f"  contenido:")
    print(f"    {str(e.contenido)[:400]}")
    print()

# También verificar si está enlazado a la lección "La coma"
Leccion = apps.get_model("core", "Leccion")
lecs = Leccion.objects.filter(ejercicios_relacionados__in=qs)
print(f"Enlazado a {lecs.count()} lecciones:")
for l in lecs:
    print(f"  id={l.id} '{l.titulo}'")