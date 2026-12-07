import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")

# Asignar tipo='seleccion_multiple' a los que no lo tengan
ids_a_fix = [2041, 2042, 2043, 2044, 879, 1402, 1407, 1429]
for ej_id in ids_a_fix:
    ej = EJ.objects.get(id=ej_id)
    if ej.tipo != "seleccion_multiple":
        print(f"ej.id={ej_id}  tipo {ej.tipo!r} -> 'seleccion_multiple'  Q: {(ej.enunciado or '')[:50]}")
        ej.tipo = "seleccion_multiple"
        ej.save(update_fields=["tipo"])
    else:
        print(f"ej.id={ej_id}  tipo ya es 'seleccion_multiple'  (no tocar)")
print("OK")