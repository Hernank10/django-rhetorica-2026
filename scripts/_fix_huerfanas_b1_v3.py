import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
from django.db.models import Max
EJ = apps.get_model("core", "EjercicioLectura")
TL = apps.get_model("core", "TecnicaLectura")

# Rellenar con las 5 técnicas huérfanas reales
nuevas = [
    {"tec_num": 41,  # "Le pesaba el alma" / "El corazón le daba un vuelco"
     "enunciado": "En 'Lucía sintió que el corazón le daba un vuelco', ¿qué significa esa expresión?",
     "opciones": ["Que se sorprendió o emocionó mucho", "Que le dolía el pecho", "Que tenía frío", "Que estaba cansada"],
     "correcta": "A",
     "explicacion": "'El corazón le daba un vuelco' es una expresión que indica sorpresa o emoción intensa."},
    {"tec_num": 11,  # relación entre personajes
     "enunciado": "¿Qué relación hay entre Lucía y Rosa?",
     "opciones": ["Rosa es la dueña de la biblioteca secreta", "Rosa es la madre de Lucía", "Rosa es una clienta de la panadería", "Rosa es la bibliotecaria del barrio"],
     "correcta": "A",
     "explicacion": "Rosa es la mujer mayor que atiende la biblioteca secreta."},
    {"tec_num": 27,  # ejemplo que ilustra una idea
     "enunciado": "¿Qué ejemplo usa el texto para ilustrar que los libros se regalan?",
     "opciones": ["El libro de tapas azules que Rosa le da a Lucía", "Un estudio de Stanford", "Un insulto pequeño", "Una huella duradera"],
     "correcta": "A",
     "explicacion": "Rosa le regala a Lucía un libro de tapas azules como ejemplo de que los libros se regalan."},
    {"tec_num": 47,  # información explícita del texto
     "enunciado": "¿Cuántos años llevaba la biblioteca cerrada al público?",
     "opciones": ["Más de cincuenta años", "Dos semanas", "Un año", "Diez años"],
     "correcta": "A",
     "explicacion": "El texto dice: 'la biblioteca llevaba cerrada al público más de cincuenta años'."},
    {"tec_num": 66,  # doble sentido
     "enunciado": "En 'los libros no se prestan, se regalan', ¿qué doble sentido tiene la expresión?",
     "opciones": ["Literal: no se prestan; metafórico: se regalan a quien los merece", "Solo literal", "Solo metafórico", "No tiene doble sentido"],
     "correcta": "A",
     "explicacion": "La expresión tiene un sentido literal (no se prestan) y otro metafórico (se regalan a quien los merece)."},
]
max_orden = EJ.objects.filter(texto_id=7).aggregate(m=Max("orden"))["m"] or 0
creados = 0
for i, n in enumerate(nuevas, start=1):
    tec = TL.objects.filter(numero=n["tec_num"], nivel_mcer="B1").first()
    if not tec:
        print(f"SKIP tec_num={n['tec_num']} no existe B1"); continue
    if EJ.objects.filter(texto_id=7, enunciado=n["enunciado"]).exists():
        print(f"SKIP duplicado: {n['enunciado'][:50]}"); continue
    ej = EJ.objects.create(texto_id=7, tecnica=tec, enunciado=n["enunciado"],
        tipo="multiple_choice",
        payload={"opciones": n["opciones"], "correcta": n["correcta"], "explicacion": n["explicacion"]},
        orden=max_orden + i)
    print(f"CREADO ej.id={ej.id}  tec=#{tec.numero}  orden={ej.orden}")
    creados += 1
print(f"OK {creados} nuevos")