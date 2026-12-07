# scripts/_verificar_candidatos_a1.py
# v2: primero descubre valores de nivel y estructura de contenido,
# luego busca candidatos A1 por nivel + palabras clave.
# Solo lectura.

import os, sys, json
from pathlib import Path
from collections import Counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.apps import apps
from django.db.models import Q

EjercicioLinguistico = apps.get_model("core", "EjercicioLinguistico")


# ---------------------------------------------------------------------------
# 1) DESCUBRIR: valores de nivel, estructura de contenido
# ---------------------------------------------------------------------------

def descubrir():
    print("=" * 70)
    print("1) VALORES DEL CAMPO 'nivel'")
    print("=" * 70)

    # Choices declaradas
    campo_nivel = EjercicioLinguistico._meta.get_field("nivel")
    print(f"Choices declaradas: {campo_nivel.choices}")
    print()

    # Valores reales en BD
    valores = Counter(EjercicioLinguistico.objects.values_list("nivel", flat=True))
    for v, n in sorted(valores.items(), key=lambda x: -x[1]):
        print(f"  nivel={v!r:<20} {n:>5} ejercicios")

    print("\n" + "=" * 70)
    print("2) ESTRUCTURA DEL CAMPO 'contenido' (JSON)")
    print("=" * 70)

    # Coger 3 ejemplos de categorías distintas
    for cat in ["redaccion", "fonetica", "gramatica"]:
        ej = EjercicioLinguistico.objects.filter(categoria=cat).first()
        if not ej:
            continue
        print(f"\n--- id={ej.id} [{cat}] nivel={ej.nivel!r} tipo={ej.tipo!r} ---")
        print(f"título: {ej.titulo}")
        contenido = ej.contenido
        if isinstance(contenido, dict):
            print(f"claves de contenido: {list(contenido.keys())}")
            print("contenido (primeros 800 chars):")
            print("  " + json.dumps(contenido, ensure_ascii=False, indent=2)[:800].replace("\n", "\n  "))
        else:
            print(f"contenido (no dict): {str(contenido)[:500]}")

    print("\n" + "=" * 70)
    print("3) ¿HAY EJERCICIOS CON nivel A1/BASICO/PRINCIPIANTE?")
    print("=" * 70)
    for niv in ["a1", "A1", "basico", "básico", "principiante", "inicial"]:
        n = EjercicioLinguistico.objects.filter(nivel__iexact=niv).count()
        if n > 0:
            print(f"  nivel={niv!r}: {n} ejercicios")


# ---------------------------------------------------------------------------
# 2) BUSCAR candidatos por lección (usando nivel + keywords en titulo)
# ---------------------------------------------------------------------------

MAPA = {
    "El alfabeto español": (
        ["redaccion", "linguistica", "fonetica"],
        ["alfabeto", "abecedario", "letra"],
    ),
    "Las cinco vocales": (
        ["fonetica", "fonologia", "linguistica"],
        ["vocal", "sonido", "fonema"],
    ),
    "Consonantes especiales: ñ, ll, rr, ch": (
        ["fonetica", "fonologia", "linguistica"],
        ["ñ", "ll", "rr", "ch", "dígrafo", "digrafo"],
    ),
    "Práctica: reconocer y clasificar sonidos": (
        ["fonetica", "fonologia"],
        ["sonido", "clasificar", "vocal", "consonante"],
    ),
    "Uso de mayúsculas": (
        ["redaccion"],
        ["mayúscula", "mayuscula"],
    ),
    "La h muda": (
        ["redaccion"],
        ["h muda", "hache"],
    ),
    "B y V: cuándo usar cada una": (
        ["redaccion"],
        ["b/v", "be", "uve", "b y v"],
    ),
    "Práctica: dictado y corrección": (
        ["redaccion"],
        ["dictado", "corrección", "correccion", "ortografía"],
    ),
    "La sílaba tónica": (
        ["fonetica", "fonologia", "linguistica"],
        ["sílaba", "silaba", "tónica", "tonica"],
    ),
    "Tilde diacrítica": (
        ["redaccion"],
        ["tilde", "diacrítica", "diacritica", "acento"],
    ),
    "Signos de puntuación básicos": (
        ["redaccion"],
        ["puntuación", "puntuacion", "coma", "punto", "interrogación"],
    ),
    "Práctica: acentuar y puntuar": (
        ["redaccion"],
        ["acentuar", "puntuar", "acento", "tilde"],
    ),
}


def buscar():
    print("\n\n" + "=" * 70)
    print("4) BÚSQUEDA DE CANDIDATOS POR LECCIÓN (solo titulo, sin enunciado)")
    print("=" * 70)

    total = {}
    for leccion, (cats, kws) in MAPA.items():
        q = Q()
        for kw in kws:
            q |= Q(titulo__icontains=kw)

        qs = EjercicioLinguistico.objects.filter(categoria__in=cats).filter(q).order_by("id")
        n = qs.count()
        total[leccion] = n

        estado = "✅" if n >= 3 else ("🟡" if n > 0 else "❌")
        print(f"\n{estado} {leccion} → {n} candidatos")

        # Mostrar los 3 primeros con su nivel y un trozo de contenido
        for e in qs[:3]:
            contenido_str = json.dumps(e.contenido, ensure_ascii=False)[:120] if isinstance(e.contenido, dict) else str(e.contenido)[:120]
            print(f"    id={e.id:>5} [{e.categoria:<12}] nivel={e.nivel!r:<12} '{e.titulo[:50]}'")
            print(f"          contenido: {contenido_str}…")

    # Resumen
    print("\n" + "=" * 70)
    print("RESUMEN")
    print("=" * 70)
    con_reuso = sum(1 for n in total.values() if n >= 3)
    con_alguno = sum(1 for n in total.values() if n > 0)
    sin_nada = sum(1 for n in total.values() if n == 0)
    print(f"  Lecciones con ≥3 candidatos: {con_reuso}/12")
    print(f"  Lecciones con 1-2 candidatos: {con_alguno - con_reuso}/12")
    print(f"  Lecciones sin candidatos:    {sin_nada}/12")


def main():
    descubrir()
    buscar()


if __name__ == "__main__":
    main()