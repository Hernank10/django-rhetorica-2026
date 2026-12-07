import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")

# Payload con opciones y correcta para los 4 ejercicios 14-17
parches = [
    {
        "ej_id": 879,
        "enunciado": "En 'Cómo hacer una tortilla', ¿qué ejemplos de ingredientes menciona el texto?",
        "opciones": ["Huevos, patatas y aceite", "Harina, agua y sal", "Arroz, tomate y cebolla"],
        "correcta": "A",
        "explicacion": "El texto dice: 'necesitas cuatro huevos, dos patatas, aceite y sal'."
    },
    {
        "ej_id": 1402,
        "enunciado": "¿Qué estructura tiene 'Cómo hacer una tortilla'?",
        "opciones": ["Introducción → pasos → conclusión", "Solo pasos", "Diálogo"],
        "correcta": "A",
        "explicacion": "El texto tiene una introducción (ingredientes), pasos ordenados (Primero... Después... Finalmente...) y una conclusión ('La tortilla está lista cuando...')."
    },
    {
        "ej_id": 1407,
        "enunciado": "¿Qué verbo se usa para 'poner en la sartén'?",
        "opciones": ["Pon", "Cocina", "Fríe"],
        "correcta": "A",
        "explicacion": "El texto dice: 'pon la mezcla en la sartén'. El verbo es 'pon' (imperativo de poner)."
    },
    {
        "ej_id": 1429,
        "enunciado": "¿Cuál es la diferencia entre 'Cómo hacer una tortilla' y 'El perro perdido'?",
        "opciones": [
            "El primero enseña pasos (instructivo); el segundo cuenta una historia (narrativo)",
            "Ambos son cuentos",
            "Ambos son recetas"
        ],
        "correcta": "A",
        "explicacion": "El texto 50 es instructivo (receta con pasos); el texto 13 es narrativo (cuento con personajes)."
    },
]

for p in parches:
    try:
        ej = EJ.objects.get(id=p["ej_id"])
    except EJ.DoesNotExist:
        print(f"SKIP ej.id={p['ej_id']} NO EXISTE")
        continue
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

print(f"OK: {len(parches)} ejercicios 14-17 con opciones y correcta reescritos")