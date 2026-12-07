import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")

# Payload completo con opciones y correcta para los 4 ejercicios nuevos
parches = [
    {
        "ej_id": 2041,
        "enunciado": "¿Cuánto tiempo hay que freír las patatas según la receta?",
        "opciones": ["Diez minutos", "Cinco minutos", "Una hora"],
        "correcta": "A",
        "explicacion": "El texto dice: 'fríelas en aceite durante diez minutos, hasta que estén doradas'."
    },
    {
        "ej_id": 2042,
        "enunciado": "En 'bate los huevos en un bol', ¿en qué modo está el verbo?",
        "opciones": ["Imperativo (da una instrucción)", "Indicativo (afirma un hecho)", "Subjuntivo (expresa duda)"],
        "correcta": "A",
        "explicacion": "El texto es una receta: los verbos están en imperativo ('pela', 'fríe', 'bate', 'mezcla', 'pon', 'cocina')."
    },
    {
        "ej_id": 2043,
        "enunciado": "¿Qué dos adjetivos describen cómo debe quedar la tortilla?",
        "opciones": ["Dorada por fuera y jugosa por dentro", "Grande y pequeña", "Fría y caliente"],
        "correcta": "A",
        "explicacion": "El texto dice: 'La tortilla está lista cuando es dorada por fuera y jugosa por dentro'."
    },
    {
        "ej_id": 2044,
        "enunciado": "¿Qué tipo de texto es 'Cómo hacer una tortilla' y por qué?",
        "opciones": ["Instructivo: da pasos ordenados con verbos en imperativo", "Narrativo: cuenta una historia", "Argumentativo: defiende una opinión"],
        "correcta": "A",
        "explicacion": "El texto da instrucciones en orden ('Primero... Después... Mientras... Luego... Finalmente...') con verbos en imperativo."
    },
]

for p in parches:
    ej = EJ.objects.get(id=p["ej_id"])
    ej.enunciado = p["enunciado"]
    ej.payload = {
        "opciones": p["opciones"],
        "correcta": p["correcta"],
        "explicacion": p["explicacion"],
    }
    ej.save()
    print(f"OK ej.id={ej.id}  tec=#{ej.tecnica.numero if ej.tecnica else '?'}  correcta={p['correcta']}")
    print(f"   Q: {p['enunciado'][:80]}")
    print(f"   Ops: {p['opciones']}")
    print()

print(f"OK: {len(parches)} ejercicios con opciones y correcta reescritos")