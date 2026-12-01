# scripts/clear_core.py
# Borra solo los modelos de la app core (catálogo), preservando auth y usuarios.
import os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps

for model in apps.get_app_config("core").get_models():
    count = model.objects.count()
    if count:
        model.objects.all().delete()
        print(f"[OK] Borrados {count} {model.__name__}")