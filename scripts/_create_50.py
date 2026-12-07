import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")
TL = apps.get_model("core", "TecnicaLectura")

nuevos = [
    {
        "tec_num": 31,  # "Localizar datos en un gráfico simple" (A1 libre) — ajusta
        "enunciado": "¿Cuánto tiempo hay que freír las patatas según la receta?",
        "opciones": ["Diez minutos", "Cinco minutos", "Una hora"],
        "correcta": "A",
        "explicacion": "El texto dice: 'fríelas en aceite durante diez minutos'."
    },
    {
        "tec_num": 32,  # "Localizar los tiempos verbales" — ajusta
        "enunciado": "En 'bate los huevos en un bol', ¿en qué modo está el verbo?",
        "opciones": ["Imperativo (da una instrucción)", "Indicativo (afirma un hecho)", "Subjuntivo (expresa duda)"],
        "correcta": "A",
        "explicacion": "El texto es una receta: los verbos están en imperativo ('pela', 'fríe', 'bate', 'mezcla', 'pon', 'cocina')."
    },
    {
        "tec_num": 33,  # "Localizar adjetivos valorativos" — ajusta
        "enunciado": "¿Qué dos adjetivos describen cómo debe quedar la tortilla?",
        "opciones": ["Dorada por fuera y jugosa por dentro", "Grande y pequeña", "Fría y caliente"],
        "correcta": "A",
        "explicacion": "El texto dice: 'La tortilla está lista cuando es dorada por fuera y jugosa por dentro'."
    },
    {
        "tec_num": 38,  # "Localizar los diálogos en un texto narrativo" — ajusta
        "enunciado": "¿Qué tipo de texto es 'Cómo hacer una tortilla' y por qué?",
        "opciones": ["Instructivo: da pasos ordenados con verbos en imperativo", "Narrativo: cuenta una historia", "Argumentativo: defiende una opinión"],
        "correcta": "A",
        "explicacion": "El texto da instrucciones en orden ('Primero... Después... Mientras... Luego... Finalmente...') con verbos en imperativo."
    },
]
for n in nuevos:
    tec = TL.objects.filter(numero=n["tec_num"], nivel_mcer="A1").first()
    if not tec:
        print(f"SKIP tec_num={n['tec_num']} (no existe en A1)")
        continue
    ej = EJ.objects.create(
        texto_id=50, tecnica=tec, enunciado=n["enunciado"],
        payload={"opciones": n["opciones"], "correcta": n["correcta"], "explicacion": n["explicacion"]},
    )
    print(f"CREADO ej.id={ej.id}  tec=#{tec.numero}  Q: {n['enunciado'][:70]}")