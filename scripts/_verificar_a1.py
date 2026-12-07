# scripts/_verificar_a1.py
# Verificación de los 36 ejercicios A1 creados.

import os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.apps import apps

Leccion              = apps.get_model("core", "Leccion")
EjercicioLinguistico = apps.get_model("core", "EjercicioLinguistico")

print("=" * 70)
print("VERIFICACIÓN: 36 EJERCICIOS A1")
print("=" * 70)

# 1) Ejercicios lengua_a1
qs = EjercicioLinguistico.objects.filter(categoria="lengua_a1")
print(f"\nEjercicios categoria='lengua_a1': {qs.count()}")
print(f"  tipo='multiple_choice':          {qs.filter(tipo='multiple_choice').count()}")
print(f"  nivel=1:                         {qs.filter(nivel=1).count()}")

# 2) M2M en las 12 lecciones
lecs = Leccion.objects.filter(modulo__curso_id=25, modulo__orden__lte=3).order_by(
    "modulo__orden", "orden"
)
print(f"\nM2M por lección (12 lecciones módulos 1-3):")
total_m2m = 0
for l in lecs:
    n = l.ejercicios_relacionados.count()
    total_m2m += n
    status = "✅" if n == 3 else ("⚠️" if n > 0 else "❌")
    print(f"  {status} '{l.titulo[:48]:<48}' → {n}")

print(f"\nTOTAL M2M: {total_m2m}")

# 3) ¿Quedan [TEST-A1]?
tests = EjercicioLinguistico.objects.filter(titulo__startswith="[TEST-A1]")
print(f"\nEjercicios '[TEST-A1]' residuales: {tests.count()}")

# 4) Resumen
print("\n" + "=" * 70)
if qs.count() == 36 and total_m2m == 36 and tests.count() == 0:
    print("✅ TODO OK: 36 ejercicios, 36 M2M, 0 tests residuales")
else:
    print(f"⚠️ REVISAR: {qs.count()} ejercicios, {total_m2m} M2M, {tests.count()} tests")
print("=" * 70)