import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")

# Contaminados reales del 50
reassign = {
    268: 15,   # "¿Qué ocurre primero en el cuento? (Sofía)" -> La fiesta de cumpleaños
    285: 16,   # "¿Hay alguna contradicción? (cerdos/gallinas)" -> Los animales de la granja
    811: 49,   # "Pablo salió de su casa" -> La casa de Pablo
    877: 16,   # "apariencias engañan (huevo grande)" -> Los animales de la granja
}
for ej_id, tx_id in reassign.items():
    ej = EJ.objects.get(id=ej_id)
    print(f"ej.id={ej_id}  texto_actual={ej.texto_id} -> nuevo={tx_id}  Q: {(ej.enunciado or '')[:70]}")
    ej.texto_id = tx_id
    ej.save(update_fields=["texto_id"])
print(f"\nOK: {len(reassign)} contaminados reales reasignados")