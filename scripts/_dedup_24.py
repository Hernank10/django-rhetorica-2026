import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")

# IDs altos (variantes "Según el texto") a eliminar
delete_ids = [1649, 1723, 1725, 1726, 1727, 1728, 1729, 1730, 1732, 1734, 1735, 1736, 1739, 1740]
for ej_id in delete_ids:
    try:
        ej = EJ.objects.get(id=ej_id)
        print(f"DELETE ej.id={ej_id}  tec=#{ej.tecnica.numero if ej.tecnica else '?'}  Q: {(ej.enunciado or '')[:70]}")
        ej.delete()
    except EJ.DoesNotExist:
        print(f"SKIP ej.id={ej_id} (no existe)")
print(f"\nOK: {len(delete_ids)} ejercicios eliminados")