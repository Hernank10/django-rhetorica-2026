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

# 2 técnicas huérfanas restantes: #67 (humor) y #68 (hipérbole)
nuevas = [
    {"tec_num": 67,
     "enunciado": "En 'Lucía se quedó muda. ¿Quién era aquella mujer? ¿Cómo sabía su nombre?', ¿qué función cumple la sorpresa?",
     "opciones": ["Crear intriga y humor por la situación inesperada", "Criticar a Rosa", "Mostrar enfado", "Crear tensión dramática"],
     "correcta": "A",
     "explicacion": "La sorpresa de Lucía crea intriga y un toque de humor por lo absurdo de la situación."},
    {"tec_num": 68,
     "enunciado": "En 'Lucía volvió a casa corriendo, con el libro apretado contra el pecho', ¿qué exagera el texto?",
     "opciones": ["La emoción de Lucía por el libro", "La velocidad de Lucía", "El tamaño del libro", "La distancia a casa"],
     "correcta": "A",
     "explicacion": "El texto exagera la emoción de Lucía: vuelve corriendo con el libro apretado contra el pecho."},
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