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

# Mapa: ej_id -> texto_id correcto
reassign = {
    782:  10,   # moda rápida
    1656: 10,   # moda rápida
    412:  26,   # cuidadores (ajusta si es 27)
    1694: 26,   # cuidadores
    418:  26,   # cuidadores
    1700: 26,   # cuidadores
}
for ej_id, tx_id in reassign.items():
    ej = EJ.objects.get(id=ej_id)
    print(f"ej.id={ej_id}  texto_actual={ej.texto_id} -> nuevo={tx_id}  Q: {(ej.enunciado or '')[:70]}")
    ej.texto_id = tx_id
    ej.save(update_fields=["texto_id"])
print(f"\nOK: {len(reassign)} ejercicios reasignados")