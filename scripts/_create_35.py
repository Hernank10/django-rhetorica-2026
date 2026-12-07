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

# Técnicas C2 libres (verificar con _map_tecnicas_c2.py)
# Usar técnicas que el 35 no use. El 35 usa: 63, 64, 68, 72, 73, 76, 77, 78
nuevas = [
    {"tec_num": 59, "enunciado": "¿Qué representaba el padre de la narradora?",
     "opciones": ["Un síntoma: su silencio decía lo que sus palabras callaban", "Un hombre alegre", "Un viajero", "Un profesor"],
     "correcta": "A",
     "explicacion": "El texto dice: 'Mi padre era un síntoma: su silencio decía lo que sus palabras callaban'."},
    {"tec_num": 66, "enunciado": "¿Por qué la narradora rechazaba a su abuela?",
     "opciones": ["Porque su cuerpo le recordaba su propio cuerpo futuro y mortal", "Porque era mala persona", "Porque no la quería", "Porque vivía lejos"],
     "correcta": "A",
     "explicacion": "El texto dice: 'Mi abuela era mi propio cuerpo futuro, y por eso la rechazaba'."},
    {"tec_num": 67, "enunciado": "¿Qué encontró la narradora detrás del espejo roto?",
     "opciones": ["Un pasillo que llevaba a una habitación que no estaba en los planos", "Un tesoro", "Un jardín", "Nada"],
     "correcta": "A",
     "explicacion": "El texto dice: 'Detrás del espejo había... un pasillo que llevaba a una habitación que no estaba en los planos'."},
    {"tec_num": 69, "enunciado": "¿Por qué la niña del espejo no era la narradora?",
     "opciones": ["Porque era un simulacro: una copia sin original que creaba en lugar de reflejar", "Porque era su hermana", "Porque era un sueño", "Porque era mayor"],
     "correcta": "A",
     "explicacion": "El texto dice: 'Era un simulacro... una copia sin original, una imagen que sustituye a la realidad y la produce'."},
    {"tec_num": 70, "enunciado": "¿Qué era la lengua de la madre para la narradora?",
     "opciones": ["Su herencia perdida, su colonialidad: la lengua que el poder borró", "Una lengua inventada", "Una lengua extranjera sin importancia", "Una lengua que la madre le enseñó"],
     "correcta": "A",
     "explicacion": "El texto dice: 'Esa lengua era mi herencia pérdida, mi colonialidad (Quijano, Mignolo)'."},
    {"tec_num": 71, "enunciado": "¿Qué era el cuerpo de la madre?",
     "opciones": ["Un cuerpo marcado por la diferencia sexual, un cuerpo para otros", "Un cuerpo libre", "Un cuerpo sin historia", "Un cuerpo joven"],
     "correcta": "A",
     "explicacion": "El texto dice: 'Su cuerpo era un cuerpo para otros... un cuerpo marcado por la diferencia sexual (Irigaray)'."},
    {"tec_num": 72, "enunciado": "¿Qué era la casa de la infancia para la narradora?",
     "opciones": ["Un panóptico: la mirada del otro internalizada", "Un lugar feliz", "Una cárcel literal", "Un paraíso perdido"],
     "correcta": "A",
     "explicacion": "El texto dice: 'Era un panóptico (Foucault): la mirada del otro estaba internalizada'."},
]
max_orden = EJ.objects.filter(texto_id=35).aggregate(m=Max("orden"))["m"] or 0
creados = 0
for i, n in enumerate(nuevas, start=1):
    tec = TL.objects.filter(numero=n["tec_num"], nivel_mcer="C2").first()
    if not tec:
        print(f"SKIP tec_num={n['tec_num']} no existe C2"); continue
    if EJ.objects.filter(texto_id=35, enunciado=n["enunciado"]).exists():
        print(f"SKIP duplicado: {n['enunciado'][:50]}"); continue
    ej = EJ.objects.create(texto_id=35, tecnica=tec, enunciado=n["enunciado"],
        tipo="multiple_choice",
        payload={"opciones": n["opciones"], "correcta": n["correcta"], "explicacion": n["explicacion"]},
        orden=max_orden + i)
    print(f"CREADO ej.id={ej.id}  tec=#{tec.numero}  orden={ej.orden}")
    creados += 1
print(f"OK {creados} nuevos")