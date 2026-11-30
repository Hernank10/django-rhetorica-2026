# scripts/_create_52.py
# Densifica el texto 52 con 4 nuevos ejercicios anclados al cuerpo de 4 párrafos.
# Uso:
#   python scripts\_create_52.py            # dry-run
#   python scripts\_create_52.py --apply    # aplica

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.apps import apps

EJ = apps.get_model("core", "EjercicioLectura")
TX = apps.get_model("core", "Texto")
TEC = apps.get_model("core", "TecnicaLectura")

TEXTO_ID = 52

# (tec_numero, enunciado, opciones, correcta, explicacion)
NUEVOS = [
    (
        96,
        "¿Qué se presenta en el primer párrafo?",
        [
            "La cafetería de Marta y su rutina de la mañana.",
            "El pedido de la clienta.",
            "La cuenta final y la despedida.",
        ],
        "A",
        "El primer párrafo presenta la cafetería, a Marta y su rutina de apertura.",
    ),
    (
        4,
        "¿Dónde está la cafetería de Marta?",
        [
            "En el centro.",
            "En la playa.",
            "En el campo.",
        ],
        "A",
        "El primer párrafo dice que la cafetería está en el centro.",
    ),
    (
        5,
        "¿A qué hora abre Marta la cafetería?",
        [
            "A las siete de la mañana.",
            "A las nueve de la mañana.",
            "A las doce del mediodía.",
        ],
        "A",
        "El primer párrafo dice que Marta abre a las siete de la mañana.",
    ),
    (
        20,
        "¿De qué color es el abrigo de la clienta?",
        [
            "Azul.",
            "Rojo.",
            "Verde.",
        ],
        "A",
        "El segundo párrafo dice que la clienta entra con un abrigo azul.",
    ),
]


def main():
    aplicar = "--apply" in sys.argv
    try:
        tx = TX.objects.get(id=TEXTO_ID)
    except TX.DoesNotExist:
        print(f"[ERROR] No existe Texto id={TEXTO_ID}")
        return 1

    orden_actual = EJ.objects.filter(texto_id=TEXTO_ID).count()
    print(f"Texto {TEXTO_ID}: {orden_actual} ejercicios actuales\n")

    for tec_num, enunciado, opciones, correcta, explicacion in NUEVOS:
        tec = TEC.objects.filter(nivel_mcer="A1", numero=tec_num).first()
        if not tec:
            print(f"[WARN] Técnica A1 #{tec_num} no existe")
            continue
        if EJ.objects.filter(texto_id=TEXTO_ID, enunciado=enunciado).exists():
            print(f"[SKIP] ya existe: {enunciado[:60]}")
            continue
        orden_actual += 1
        if not aplicar:
            print(f"[DRY] tec#{tec_num} orden={orden_actual} Q: {enunciado[:60]}")
            continue
        EJ.objects.create(
            texto=tx,
            tecnica=tec,
            enunciado=enunciado,
            tipo="multiple_choice",
            payload={"opciones": opciones, "correcta": correcta, "explicacion": explicacion},
            orden=orden_actual,
        )
        print(f"[OK] tec#{tec_num} orden={orden_actual} Q: {enunciado[:60]}")

    if not aplicar:
        print("\n[DRY-RUN] Ejecuta con --apply para aplicar.")


if __name__ == "__main__":
    main()