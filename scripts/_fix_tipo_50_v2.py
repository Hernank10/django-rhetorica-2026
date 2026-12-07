import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")

# El valor correcto es 'multiple_choice' (lo que espera la vista de evaluacion)
ids_a_fix = [2041, 2042, 2043, 2044, 879, 1402, 1407, 1429]
for ej_id in ids_a_fix:
    ej = EJ.objects.get(id=ej_id)
    if ej.tipo != "multiple_choice":
        print(f"ej.id={ej_id}  tipo {ej.tipo!r} -> 'multiple_choice'  Q: {(ej.enunciado or '')[:50]}")
        ej.tipo = "multiple_choice"
        ej.save(update_fields=["tipo"])
    else:
        print(f"ej.id={ej_id}  tipo ya es 'multiple_choice'  (no tocar)")
print("OK")