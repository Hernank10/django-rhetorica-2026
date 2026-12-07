# scripts/_diag_ejercicios_linguisticos.py
# Diagnóstico de EjercicioLinguistico: categorías, tipos, cantidades, títulos.
# Solo lectura.

import os, sys
from pathlib import Path
from collections import Counter, defaultdict

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.apps import apps

EjercicioLinguistico = apps.get_model("core", "EjercicioLinguistico")
Leccion             = apps.get_model("core", "Leccion")


def main():
    print("=== EjercicioLinguistico: categorías ===")
    cats = Counter(EjercicioLinguistico.objects.values_list("categoria", flat=True))
    for cat, n in sorted(cats.items(), key=lambda x: -x[1]):
        print(f"  {cat or '(vacío)':<30} {n:>4}")

    print("\n=== EjercicioLinguistico: tipos ===")
    tipos = Counter(EjercicioLinguistico.objects.values_list("tipo", flat=True))
    for t, n in sorted(tipos.items(), key=lambda x: -x[1]):
        print(f"  {t or '(vacío)':<30} {n:>4}")

    print("\n=== Ejercicios por categoría (muestra 3 títulos) ===")
    por_cat = defaultdict(list)
    for e in EjercicioLinguistico.objects.all().order_by("id"):
        por_cat[e.categoria].append(e)
    for cat in sorted(por_cat.keys(), key=lambda c: (c is None, c or "")):
        ejercicios = por_cat[cat]
        print(f"\n  [{cat or '(vacío)'}] — {len(ejercicios)} ejercicios")
        for e in ejercicios[:3]:
            print(f"    id={e.id:>4}  {e.titulo[:70]}")

    print("\n=== M2M actual: qué tiene cada lección del Curso 25 ===")
    for l in Leccion.objects.filter(modulo__curso_id=25).order_by("modulo__orden", "orden"):
        n = l.ejercicios_relacionados.count()
        if n:
            ids = list(l.ejercicios_relacionados.values_list("id", flat=True))
            cats_leccion = list(l.ejercicios_relacionados.values_list("categoria", flat=True))
            print(f"  Lección {l.id} '{l.titulo[:40]}' → ej={n} ids={ids} cats={cats_leccion}")

    print("\n=== RESUMEN ===")
    total_lec_con_m2m = Leccion.objects.filter(
        modulo__curso_id=25, ejercicios_relacionados__isnull=False
    ).distinct().count()
    print(f"  Total EjercicioLinguistico: {EjercicioLinguistico.objects.count()}")
    print(f"  Lecciones del Curso 25 con M2M: {total_lec_con_m2m}")


if __name__ == "__main__":
    main()