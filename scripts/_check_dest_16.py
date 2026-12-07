import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")

for tx_id in (9, 13, 47):
    print(f"\n=== Texto {tx_id} ===")
    for ej in EJ.objects.filter(texto_id=tx_id).order_by("orden", "id"):
        print(f"  ej.id={ej.id:>5} tec=#{ej.tecnica.numero if ej.tecnica else '?':>3} Q: {(ej.enunciado or '')[:80]}")