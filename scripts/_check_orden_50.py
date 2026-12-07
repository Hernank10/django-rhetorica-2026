import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")

print("=== Texto 50: orden de los 17 ejercicios ===")
for ej in EJ.objects.filter(texto_id=50).order_by("id"):
    print(f"ej.id={ej.id:>5}  orden={ej.orden!r:>5}  tec=#{ej.tecnica.numero if ej.tecnica else '?'}  Q: {(ej.enunciado or '')[:60]}")