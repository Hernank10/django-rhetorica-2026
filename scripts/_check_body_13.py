import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
TX = apps.get_model("core", "Texto")

tx = TX.objects.get(id=13)
print(f"Texto 13: {tx.titulo}  [{tx.nivel_mcer}]  tipo={getattr(tx,'tipo',None)}")
print(f"Palabras: {len((tx.cuerpo or '').split())}")
print()
print("=== CUERPO ===")
print(tx.cuerpo)
print()
print("=== FIN CUERPO ===")