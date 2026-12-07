import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")

for ej_id in [879, 878]:
    ej = EJ.objects.get(id=ej_id)
    print(f"RESTORE ej.id={ej_id}  texto_actual={ej.texto_id} -> nuevo=50  Q: {(ej.enunciado or '')[:70]}")
    ej.texto_id = 50
    ej.save(update_fields=["texto_id"])
print("OK: 879 y 878 devueltos al 50")