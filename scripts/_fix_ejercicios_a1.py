# scripts/_fix_ejercicios_a1.py
# Fix del bug de títulos duplicados en _gen_ejercicios_a1.py.
# El título "¿Cuál es correcta?" aparecía 3 veces con contenidos distintos;
# get_or_create solo creó 1 y lo enlazó a 3 lecciones, dejando 2 con contenido
# incorrecto. Este script:
#   1) Borra ese ejercicio compartido (y sus M2M)
#   2) Crea 3 ejercicios con títulos únicos y el contenido correcto
#   3) Los enlaza a sus lecciones respectivas
# Idempotente. Dry-run por defecto.
# Uso:
#   python scripts\_fix_ejercicios_a1.py           # dry-run
#   python scripts\_fix_ejercicios_a1.py --apply   # aplica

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

CURSO_ID = 25


def mc(enunciado, opciones, correcta, retro, pista):
    return {
        "enunciado": enunciado,
        "opciones": opciones,
        "respuesta_correcta": correcta,
        "retroalimentacion_adaptativa": retro,
        "pista": pista,
    }


# 3 ejercicios con títulos únicos que reemplazan al "¿Cuál es correcta?" compartido
FIXES = [
    ("B y V: cuándo usar cada una",
     "¿Cuál palabra está bien escrita? (B/V)",
     mc("¿Cuál de estas palabras está bien escrita?",
        ["octavo", "octabo", "ogtabo"], "octavo",
        "Los adjetivos terminados en -avo, -ava se escriben con v.",
        "Es el número 8 en una serie.")),
    ("Práctica: dictado y corrección",
     "¿Cuál oración está bien escrita? (dictado)",
     mc("¿Cuál de estas oraciones está bien escrita?",
        ["Vine a la biblioteca.", "vine a la biblioteca.", "Vine A La Biblioteca."],
        "Vine a la biblioteca.",
        "Solo la primera letra va en mayúscula. El resto en minúscula.",
        "Mayúscula solo al principio.")),
    ("Signos de puntuación básicos",
     "¿Cuál oración está bien puntuada?",
     mc("¿Cuál de estas oraciones está bien puntuada?",
        ["¿Cómo estás?", "?Cómo estás?", "Como estás"], "¿Cómo estás?",
        "Las interrogaciones necesitan apertura (¿) y cierre (?).",
        "Signos dobles: apertura y cierre.")),
]


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== FIX EJERCICIOS A1  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

    stats = {"dup_del": 0, "dup_unlinked": 0, "new_ok": 0, "new_skip": 0, "m2m_add": 0}

    try:
        with transaction.atomic():
            # 1) Detectar y eliminar el ejercicio compartido
            dup = EjercicioLinguistico.objects.filter(
                categoria="lengua_a1",
                titulo="¿Cuál es correcta?",
            ).first()

            if dup:
                n_lecs = dup.lecciones_relacionadas.count()
                print(f"[DEL] id={dup.id} '{dup.titulo}' (enlazado a {n_lecs} lecciones)")
                for lec in dup.lecciones_relacionadas.all():
                    print(f"   → desenlazando de '{lec.titulo}'")
                    lec.ejercicios_relacionados.remove(dup)
                    stats["dup_unlinked"] += 1
                dup.delete()
                stats["dup_del"] += 1
            else:
                print("[SKIP] No se encontró el ejercicio compartido (ya fixado)")

            # 2) Crear los 3 con títulos únicos
            print(f"\nCreando {len(FIXES)} ejercicios con títulos únicos:")
            for lec_titulo, titulo, contenido in FIXES:
                lec = Leccion.objects.filter(
                    modulo__curso_id=CURSO_ID, titulo=lec_titulo
                ).first()
                if not lec:
                    print(f"  [WARN] Lección '{lec_titulo}' no encontrada")
                    continue

                ej, created = EjercicioLinguistico.objects.get_or_create(
                    titulo=titulo,
                    defaults={
                        "categoria": "lengua_a1",
                        "nivel": 1,
                        "tipo": "multiple_choice",
                        "puntos": 10,
                        "contenido": contenido,
                    },
                )
                stats["new_ok" if created else "new_skip"] += 1
                print(f"  [{'OK' if created else 'SKIP'}] id={ej.id} → '{lec.titulo[:30]}' :: {titulo[:50]}")

                if not lec.ejercicios_relacionados.filter(id=ej.id).exists():
                    lec.ejercicios_relacionados.add(ej)
                    stats["m2m_add"] += 1

            if not aplicar:
                transaction.set_rollback(True)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        raise

    print("\n" + "=" * 70)
    print("RESUMEN")
    print("=" * 70)
    print(f"  Ejercicios duplicados eliminados: {stats['dup_del']}")
    print(f"  M2M desenlazados del duplicado:   {stats['dup_unlinked']}")
    print(f"  Ejercicios nuevos creados:        {stats['new_ok']}")
    print(f"  Ejercicios ya existentes (skip):  {stats['new_skip']}")
    print(f"  Vínculos M2M nuevos:              {stats['m2m_add']}")
    if not aplicar:
        print("\n[DRY-RUN] Transacción revertida. Ejecuta con --apply para persistir.")


if __name__ == "__main__":
    run()