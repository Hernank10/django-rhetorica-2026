import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")

ej = EJ.objects.get(id=1438)  # ajusta al ej_id real del #17
p = dict(ej.payload) if isinstance(ej.payload, dict) else {}
p['opciones'] = [
    "El primero enseña pasos (texto instructivo); el segundo cuenta una historia (texto narrativo)",
    "Ambos son cuentos",
    "Ambos son recetas"
]
p['correcta'] = "A"
p['explicacion'] = "El texto 50 es instructivo (receta con pasos); el texto 13 es narrativo (cuento con personajes)."
ej.enunciado = "¿Qué diferencia hay entre 'Cómo hacer una tortilla' (texto 50) y 'El perro perdido' (texto 13)?"
ej.payload = p
ej.save()
print("OK: 1438 reformulado")