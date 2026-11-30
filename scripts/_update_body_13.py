# scripts/_update_body_13.py
# Cierre texto 13 "El perro perdido" (A1): cuerpo 1 párrafo -> 4 párrafos (~205 palabras).
# Uso:
#   python scripts\_update_body_13.py            # dry-run
#   python scripts\_update_body_13.py --apply    # aplica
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

TEXTO_ID = 13

NUEVO_CUERPO = (
    "Ayer por la tarde, Lucía llevó a su perro Toby al parque del barrio. "
    "Toby es un perro pequeño, de color marrón y con las orejas largas. "
    "Lucía y Toby van al parque todos los días después del colegio. "
    "A Lucía le gusta mucho jugar con él.\n\n"
    "Mientras jugaban a la pelota, Toby se alejó persiguiendo una paloma. "
    "La paloma voló hacia los árboles y Toby corrió detrás de ella. "
    "Lucía lo llamó, pero Toby no la escuchó. Cuando Lucía se dio cuenta, Toby ya no estaba cerca.\n\n"
    "Lucía lo buscó durante una hora por los caminos del parque, pero no lo encontró. "
    "Estaba muy preocupada y tenía ganas de llorar. Preguntó a varias personas, pero nadie lo había visto. "
    "Al final, un vecino le dijo que había visto un perro pequeño cerca de la fuente.\n\n"
    "Allí estaba Toby, bebiendo agua de la fuente. Lucía lo abrazó fuerte y volvieron a casa juntos. "
    "Desde ese día, Lucía nunca más lo dejó suelto en el parque. "
    "Para ella, Toby es su mejor amigo y no quiere volver a perderlo."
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