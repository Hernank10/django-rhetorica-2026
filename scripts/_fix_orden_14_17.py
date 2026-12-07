import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
from django.db.models import Max
EJ = apps.get_model("core", "EjercicioLectura")

# Ver orden actual de todos los del 50
print("=== Orden actual texto 50 ===")
for ej in EJ.objects.filter(texto_id=50).order_by("orden", "id"):
    print(f"  ej.id={ej.id:>5}  orden={ej.orden!r:>5}  Q: {(ej.enunciado or '')[:60]}")
print()

# Asignar orden a los que no lo tengan
max_orden = EJ.objects.filter(texto_id=50).aggregate(m=Max("orden"))["m"] or 0
sin_orden = list(EJ.objects.filter(texto_id=50, orden__isnull=True).order_by("id"))
print(f"Sin orden: {[e.id for e in sin_orden]}  (max actual={max_orden})")
for i, ej in enumerate(sin_orden, start=1):
    ej.orden = max_orden + i
    ej.save(update_fields=["orden"])
    print(f"  ej.id={ej.id} -> orden={ej.orden}")
print(f"\nOK: {len(sin_orden)} ejercicios con orden asignado")