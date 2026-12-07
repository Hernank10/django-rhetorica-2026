import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")
TX = apps.get_model("core", "Texto")
tx = TX.objects.get(id=29)
ids = list(EJ.objects.filter(texto=tx).order_by("id").values_list("id", flat=True))
print(f"Texto 29 tiene {len(ids)} ejercicios:")
print(ids)