import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
TX = apps.get_model("core", "Texto")
for tx_id in [13, 49, 50, 54]:
    tx = TX.objects.get(id=tx_id)
    print(f"\n=== Texto {tx_id}: {tx.titulo}  [{tx.nivel_mcer}]  tipo={getattr(tx,'tipo',None)} ===")
    print(tx.cuerpo)