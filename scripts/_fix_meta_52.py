# scripts/_fix_meta_52.py
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")
TEXTO_ID = 52

CAMBIOS = {
    1409: {
        "enunciado": "¿Dónde trabaja Marta?",
        "payload": {
            "opciones": ["En una cafetería pequeña del centro.", "En un supermercado.", "En una escuela."],
            "correcta": "A",
            "explicacion": "El primer párrafo dice que Marta trabaja en una cafetería pequeña del centro.",
        },
    },
    1401: {
        "enunciado": "En el texto, las intervenciones de los personajes van entre:",
        "payload": {
            "opciones": ["Comillas («»).", "Guiones (–).", "Paréntesis (())."],
            "correcta": "A",
            "explicacion": "El texto usa comillas («») para las intervenciones de Marta y la clienta.",
        },
    },
}


def main():
    aplicar = "--apply" in sys.argv
    print(f"Reformulando meta del texto {TEXTO_ID}\n")
    for ej_id, cambio in CAMBIOS.items():
        try:
            ej = EJ.objects.get(id=ej_id)
        except EJ.DoesNotExist:
            print(f"[SKIP] ej.id={ej_id} no existe"); continue
        if ej.texto_id != TEXTO_ID:
            print(f"[SKIP] ej.id={ej_id} ya no está en tx={TEXTO_ID} (tx={ej.texto_id})"); continue
        if (ej.enunciado or "") == cambio["enunciado"]:
            print(f"[SKIP] ej.id={ej_id} ya reformulado"); continue
        if not aplicar:
            print(f"[DRY] ej.id={ej_id} Q_antes: {(ej.enunciado or '')[:60]}")
            print(f"                Q_nuevo: {cambio['enunciado']}")
            continue
        ej.enunciado = cambio["enunciado"]
        ej.payload = cambio["payload"]
        ej.tipo = "multiple_choice"
        ej.save(update_fields=["enunciado", "payload", "tipo"])
        print(f"[OK] ej.id={ej_id} reformulado -> {cambio['enunciado']}")
    if not aplicar:
        print("\n[DRY-RUN] Ejecuta con --apply para aplicar.")


if __name__ == "__main__":
    main()