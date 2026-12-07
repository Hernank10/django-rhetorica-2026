import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")

print("=== Tipo de los 17 ejercicios del texto 50 ===")
for ej in EJ.objects.filter(texto_id=50).order_by("orden", "id"):
    p = ej.payload if isinstance(ej.payload, dict) else {}
    n_ops = len(p.get("opciones", []) or [])
    print(f"ej.id={ej.id:>5}  orden={ej.orden!r:>5}  tipo={ej.tipo!r:>25}  n_ops={n_ops}  Q: {(ej.enunciado or '')[:50]}")