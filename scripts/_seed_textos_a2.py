"""_seed_textos_a2.py - F1: siembra 10 textos A2 (7 existentes + 3 nuevos).

Rango A2: 100-200 palabras (vs 60-100 de A1).

Uso:
    python scripts/_seed_textos_a2.py            # DRY-RUN
    python scripts/_seed_textos_a2.py --apply    # Aplicar
"""
import os, sys, re, argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--apply", action="store_true")
args = parser.parse_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
if "DJANGO_SETTINGS_MODULE" not in os.environ:
    os.environ["DJANGO_SETTINGS_MODULE"] = "django_retorica.settings.dev"
import django; django.setup()
from django.apps import apps
from django.db import transaction

TX = apps.get_model("core", "Texto")

# Rango A2 (no A1)
MIN_W, MAX_W = 100, 200

def wc(text):
    text = re.sub(r"<[^>]+>", " ", str(text or ""))
    return len(re.findall(r"\b[\wáéíóúñÁÉÍÓÚÑü]+\b", text))

TEXTOS_NUEVOS = [
    {
        "titulo": "El viaje de fin de curso",
        "tipo": "narrativo",
        "cuerpo": (
            "El año pasado, mi clase hizo un viaje de fin de curso a la montaña. "
            "Salimos del instituto muy temprano, a las siete de la mañana, en un autobús grande. "
            "El viaje duró tres horas. Cuando llegamos, hacía mucho frío y estaba nevando un poco. "
            "Por la tarde, hicimos una excursión por el bosque con un guía. Vimos animales y "
            "aprendimos cosas sobre las plantas. Por la noche, cenamos todos juntos en el refugio "
            "y jugamos a juegos de mesa. Nos acostamos tarde, pero fue un día muy divertido. "
            "Al día siguiente, volvimos a casa cansados pero contentos. Fue un viaje inolvidable."
        ),
    },
    {
        "titulo": "Redes sociales: ¿sí o no?",
        "tipo": "opinion",
        "cuerpo": (
            "En mi opinión, las redes sociales tienen cosas buenas y cosas malas. Por un lado, "
            "son muy útiles para hablar con amigos y familiares que viven lejos. También sirven "
            "para compartir fotos y vídeos divertidos con la gente que queremos. Por otro lado, "
            "pueden ser malas si las usamos demasiado. Algunas personas pasan muchas horas mirando "
            "el móvil y no hablan con la gente de verdad. Además, a veces hay noticias falsas que "
            "se comparten muy rápido. Creo que la solución es usarlas con moderación. Debemos poner "
            "un límite de tiempo al día y no olvidar hablar con la gente cara a cara. Las redes "
            "sociales son una herramienta, no un modo de vida. Si las usamos bien, pueden ser muy positivas."
        ),
    },
    {
        "titulo": "El barrio donde crecí",
        "tipo": "descriptivo",
        "cuerpo": (
            "Crecí en un barrio pequeño cerca del centro de la ciudad. Cuando era niño, había "
            "muchas tiendas pequeñas y un mercado al aire libre los domingos. Mi familia y yo "
            "íbamos al parque todos los sábados. Ahora el barrio es diferente. Las tiendas pequeñas "
            "cerraron y abrieron supermercados grandes. El mercado ya no existe. En el parque hay "
            "más árboles y una fuente nueva. Mi antiguo colegio también cambió: ahora tiene un "
            "edificio nuevo y más aulas. Aunque ha cambiado mucho, todavía me gusta el barrio. "
            "Allí viven mis padres y mis amigos de la infancia. Para mí, siempre será mi casa."
        ),
    },
]

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

header("A", "ESTADO ACTUAL A2")

textos_actuales = list(TX.objects.filter(nivel_mcer="A2").order_by("id"))
print(f"  Textos A2 actuales: {len(textos_actuales)}")

en_rango = 0
for t in textos_actuales:
    w = wc(t.cuerpo)
    ok = MIN_W <= w <= MAX_W
    en_rango += int(ok)
    print(f"  [{'OK ' if ok else 'FUERA'}] id={t.id:>3}  {t.titulo[:45]:<45}  {w:>4} palabras")

print(f"\n  En rango {MIN_W}-{MAX_W}: {en_rango}/{len(textos_actuales)}")

header("B", "PLAN: 3 TEXTOS NUEVOS")

existentes_a2 = {t.titulo: t for t in textos_actuales}

crear = []
for idx, data in enumerate(TEXTOS_NUEVOS, 1):
    w = wc(data["cuerpo"])
    ok = MIN_W <= w <= MAX_W
    existente = existentes_a2.get(data["titulo"])
    accion = "UPDATE" if existente else "CREATE"
    if not existente:
        crear.append((data, w))
    print(f"  [{'OK ' if ok else 'FUERA'}] #{idx}  {accion:<6}  {data['titulo'][:40]:<40}  {w:>4} palabras")

print(f"\n  A crear: {len(crear)}")

header("C", "APLICAR" if args.apply else "DRY-RUN")

if not args.apply:
    print("  DRY-RUN. Nada modificado.")
    print(f"  Se crearian {len(crear)} textos nuevos.")
    print("  Ejecuta con --apply para escribir.")
    sys.exit(0)

with transaction.atomic():
    creados = 0
    for data, w in crear:
        TX.objects.create(
            titulo=data["titulo"],
            nivel_mcer="A2",
            cuerpo=data["cuerpo"],
            tipo=data["tipo"],
            fuente="seed_fase1_a2",
        )
        creados += 1
    print(f"\n  [OK] Creados: {creados}")

header("D", "VERIFICAR")

textos_final = list(TX.objects.filter(nivel_mcer="A2").order_by("id"))
print(f"  Total textos A2: {len(textos_final)}")
en_rango_final = 0
for t in textos_final:
    w = wc(t.cuerpo)
    ok = MIN_W <= w <= MAX_W
    en_rango_final += int(ok)
    print(f"  [{'OK ' if ok else 'FUERA'}] id={t.id:>3}  {t.titulo[:45]:<45}  {w:>4} palabras")

print(f"\n  En rango {MIN_W}-{MAX_W}: {en_rango_final}/{len(textos_final)}")

if en_rango_final == len(textos_final) and len(textos_final) >= 10:
    print(f"\n  [OK] FASE 1 A2 COMPLETA - {len(textos_final)} textos en rango")
else:
    print(f"\n  [WARN] {len(textos_final) - en_rango_final} textos fuera de rango")