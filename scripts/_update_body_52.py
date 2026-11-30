# scripts/_update_body_52.py
# Cierre texto 52 "En la cafetería" (A1): cuerpo 1 párrafo -> 4 párrafos (~200 palabras).
# Uso:
#   python scripts\_update_body_52.py            # dry-run
#   python scripts\_update_body_52.py --apply    # aplica
# Idempotente: si el cuerpo ya es el objetivo, SKIP.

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

TX = apps.get_model("core", "Texto")

TEXTO_ID = 52

NUEVO_CUERPO = (
    "Marta trabaja en una cafetería pequeña del centro. Abre a las siete de la mañana y prepara "
    "el café para los primeros clientes. La cafetería tiene mesas de madera, sillas rojas y una barra "
    "larga con pasteles. Hoy hay mucha gente porque es sábado.\n\n"
    "A las nueve entra una clienta con un abrigo azul. Se sienta cerca de la ventana y mira la carta. "
    "Marta se acerca con una sonrisa y le pregunta qué desea. La clienta dice: «Un café con leche y un "
    "croissant, por favor». Marta apunta el pedido en su libreta.\n\n"
    "Marta prepara el café con leche y lo pone en una taza blanca. El café está muy caliente. "
    "El croissant es dulce y huele a mantequilla. La clienta lo prueba y dice que está muy rico. "
    "Mientras desayuna, lee un libro y escucha música suave.\n\n"
    "Cuando termina, la clienta pide la cuenta. Marta dice: «Son tres euros con cincuenta». "
    "La clienta puede pagar con tarjeta. Se despide con una sonrisa y vuelve a la calle. "
    "Para Marta, es un placer atender a clientes tan amables."
)


def contar_parrafos(texto):
    if not texto:
        return 0
    return len([p for p in texto.split("\n\n") if p.strip()])


def main():
    aplicar = "--apply" in sys.argv
    try:
        tx = TX.objects.get(id=TEXTO_ID)
    except TX.DoesNotExist:
        print(f"[ERROR] No existe Texto id={TEXTO_ID}")
        return 1

    antes_pal = len((tx.cuerpo or "").split())
    antes_par = contar_parrafos(tx.cuerpo)
    nuevo_pal = len(NUEVO_CUERPO.split())
    nuevo_par = contar_parrafos(NUEVO_CUERPO)

    print(f"Texto {TEXTO_ID}: {tx.titulo} [{tx.nivel_mcer}]")
    print(f"ANTES: {antes_pal} palabras, {antes_par} párrafos")
    print(f"NUEVO: {nuevo_pal} palabras, {nuevo_par} párrafos")

    if (tx.cuerpo or "") == NUEVO_CUERPO:
        print("[SKIP] El cuerpo ya es el objetivo.")
        return 0
    if not aplicar:
        print("[DRY-RUN] Ejecuta con --apply para guardar.")
        return 0
    tx.cuerpo = NUEVO_CUERPO
    tx.save(update_fields=["cuerpo"])
    print("[OK] Cuerpo actualizado.")
    tx.refresh_from_db()
    print(f"VERIFICADO: {len((tx.cuerpo or '').split())} palabras, {contar_parrafos(tx.cuerpo)} párrafos")
    return 0


if __name__ == "__main__":
    sys.exit(main())