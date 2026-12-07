# scripts/_test_ejercicios_a1.py
# Crea 2 ejercicios de prueba para "El alfabeto español": uno tipo='multiple'
# y otro tipo='multiple_choice', ambos enlazados a la lección.
# Idempotente. Dry-run por defecto.
# Uso: python scripts\_test_ejercicios_a1.py [--apply]

import os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.apps import apps
from django.db import transaction

Leccion              = apps.get_model("core", "Leccion")
EjercicioLinguistico = apps.get_model("core", "EjercicioLinguistico")

CURSO_ID      = 25
LECCION_TITULO = "El alfabeto español"

TESTS = [
    {
        "tipo": "multiple",
        "titulo": "[TEST-A1] ¿Cuántas letras tiene el alfabeto? (free)",
        "contenido": {
            "pregunta": "¿Cuántas letras tiene el alfabeto castellano?",
            "respuesta": "27",
            "teoria": "El alfabeto castellano tiene 27 letras, incluida la ñ.",
            "ejemplo": "a, b, c, d, e, f, g, h, i, j, k, l, m, n, ñ, o, p, q, r, s, t, u, v, w, x, y, z",
            "fuente": "test_a1_manual",
        },
    },
    {
        "tipo": "multiple_choice",
        "titulo": "[TEST-A1] ¿Cuántas letras tiene el alfabeto? (MC)",
        "contenido": {
            "enunciado": "¿Cuántas letras tiene el alfabeto castellano?",
            "opciones": ["26", "27", "28"],
            "respuesta_correcta": "27",
            "retroalimentacion_adaptativa": "El alfabeto castellano tiene 27 letras, incluida la ñ.",
            "pista": "Cuenta la ñ además de las 26 del latín.",
        },
    },
]


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== TEST A1  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

    lec = Leccion.objects.filter(modulo__curso_id=CURSO_ID, titulo=LECCION_TITULO).first()
    if not lec:
        print(f"[ERROR] Lección '{LECCION_TITULO}' no existe")
        return
    print(f"Lección: id={lec.id} '{lec.titulo}'\n")

    try:
        with transaction.atomic():
            for t in TESTS:
                ej, created = EjercicioLinguistico.objects.get_or_create(
                    titulo=t["titulo"],
                    defaults={
                        "categoria": "lengua_a1",
                        "nivel": 1,
                        "tipo": t["tipo"],
                        "puntos": 10,
                        "contenido": t["contenido"],
                    },
                )
                print(f"[{'OK' if created else 'SKIP'}] id={ej.id} tipo={ej.tipo!r} '{ej.titulo}'")
                lec.ejercicios_relacionados.add(ej)
                print(f"   → enlazado a lección {lec.id}")
            if not aplicar:
                transaction.set_rollback(True)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        raise

    if not aplicar:
        print("\n[DRY-RUN] Transacción revertida. Ejecuta con --apply para persistir.")
    else:
        print(f"\n[OK] Persistido. Abre http://127.0.0.1:8000/cursos/curso-01/")
        print(f"     → click en 'El alfabeto español'")
        print(f"     → click en cada uno de los 2 ejercicios nuevos")


if __name__ == "__main__":
    run()