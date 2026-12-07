# scripts/_ver_diag_multiple_choice.py
# Muestra los 5 EjercicioLinguistico con tipo='multiple_choice'.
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
EjercicioLinguistico = apps.get_model("core", "EjercicioLinguistico")

qs = EjercicioLinguistico.objects.filter(tipo="multiple_choice").order_by("id")
print(f"=== {qs.count()} EjercicioLinguistico con tipo='multiple_choice' ===\n")
for e in qs:
    print(f"--- id={e.id} [{e.categoria}] nivel={e.nivel} ---")
    print(f"título: {e.titulo}")
    print(f"contenido:")
    print("  " + json.dumps(e.contenido, ensure_ascii=False, indent=2).replace("\n", "\n  ")[:1500])
    print()

# Comparar: ¿qué campos usan en produccion_libre?
print("\n=== produccion_libre (primeros 2) ===")
for e in EjercicioLinguistico.objects.filter(tipo="produccion_libre").order_by("id")[:2]:
    print(f"\n--- id={e.id} [{e.categoria}] nivel={e.nivel} ---")
    print(f"título: {e.titulo}")
    print(f"contenido: {json.dumps(e.contenido, ensure_ascii=False)[:400]}")