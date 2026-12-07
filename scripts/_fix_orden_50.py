import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")

# Asignar orden 14-17 a los 4 nuevos (despues de los 13 antiguos)
nuevos = [2041, 2042, 2043, 2044]
# Ver el max orden actual
max_orden = EJ.objects.filter(texto_id=50).aggregate(models.Max("orden"))["orden__max"] if False else None
from django.db.models import Max
max_orden = EJ.objects.filter(texto_id=50).aggregate(m=Max("orden"))["m"] or 0
print(f"max orden actual en texto 50: {max_orden}")
print()
for i, ej_id in enumerate(nuevos, start=1):
    ej = EJ.objects.get(id=ej_id)
    nuevo_orden = max_orden + i
    print(f"ej.id={ej_id}  orden actual={ej.orden!r} -> nuevo={nuevo_orden}  Q: {(ej.enunciado or '')[:60]}")
    ej.orden = nuevo_orden
    ej.save(update_fields=["orden"])
print(f"\nOK: {len(nuevos)} ejercicios con orden asignado")