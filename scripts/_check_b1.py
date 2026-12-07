import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")
for eid in [111, 112, 113, 115, 1367]:
    try:
        ej = EJ.objects.get(id=eid)
        print(f"ej.id={eid}  texto_id={ej.texto_id}  enunciado={ej.enunciado[:70]}")
    except EJ.DoesNotExist:
        print(f"ej.id={eid}  NO EXISTE")