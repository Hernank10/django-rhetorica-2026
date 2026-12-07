import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")

ej_id = 2008
nuevo = {
    "enunciado": "Según el texto, ¿qué es la abyección (Kristeva) en el texto?",
    "opciones": [
        "El reconocimiento de que lo que rechazo (la vejez, la muerte) está en mí",
        "Una simple repulsión física",
        "Una enfermedad hereditaria",
        "Un sentimiento de superioridad",
    ],
    "correcta": "A",
    "explicacion": "El texto dice: 'La abyección (Kristeva) no es solo repulsión: es el reconocimiento de que lo que rechazo está en mí'.",
}
try:
    ej = EJ.objects.get(id=ej_id)
    ej.enunciado = nuevo["enunciado"]
    ej.payload = {"opciones": nuevo["opciones"], "correcta": nuevo["correcta"], "explicacion": nuevo["explicacion"]}
    ej.save()
    print(f"OK ej.id={ej_id}  Q: {nuevo['enunciado'][:70]}")
except EJ.DoesNotExist:
    print(f"SKIP ej.id={ej_id} NO EXISTE")