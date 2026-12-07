import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")

# Eliminar los 7 duplicados (conservar 2003, 2004, 2008, 2012, 2013, 2016, 2017, 2018)
borrar = [675, 676, 680, 685, 688, 689, 690]
for ej_id in borrar:
    try:
        ej = EJ.objects.get(id=ej_id)
        print(f"DELETE ej.id={ej_id}  Q: {(ej.enunciado or '')[:60]}")
        ej.delete()
    except EJ.DoesNotExist:
        print(f"SKIP ej.id={ej_id} NO EXISTE")
print("OK dedup")