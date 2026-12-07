import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")

# Mapa: ej_id -> texto_id correcto (ajusta según _check_50.py)
reassign = {
    815:  49,   # "Pablo salió de su casa" -> La casa de Pablo
    1440: 16,   # "cerdos rosados" -> Los animales de la granja
    879:  16,   # "apariencias engañan" -> Los animales de la granja (o el que sea)
    878:  15,   # "Sofía cumple ocho años" -> La fiesta de cumpleaños
}
for ej_id, tx_id in reassign.items():
    ej = EJ.objects.get(id=ej_id)
    print(f"ej.id={ej_id}  texto_actual={ej.texto_id} -> nuevo={tx_id}  Q: {(ej.enunciado or '')[:70]}")
    ej.texto_id = tx_id
    ej.save(update_fields=["texto_id"])
print(f"\nOK: {len(reassign)} ejercicios reasignados")