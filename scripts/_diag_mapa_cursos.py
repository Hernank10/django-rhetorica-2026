# scripts/_diag_mapa_cursos.py
# Diagnóstico: para cada curso y lección, muestra qué ejercicios del pool
# encajan semánticamente (por solapamiento de tokens).
# NO modifica nada. Solo lectura.

import os, sys, re
from pathlib import Path
from collections import Counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.apps import apps

Curso                = apps.get_model("core", "Curso")
Modulo               = apps.get_model("core", "Modulo")
Leccion              = apps.get_model("core", "Leccion")
EjercicioLinguistico = apps.get_model("core", "EjercicioLinguistico")

CURSO_CATEGORIAS = {
    "Morfología":          ["morfologia", "gramatica", "linguistica"],
    "Sintaxis":            ["sintaxis", "gramatica", "linguistica"],
    "Ortografía":          ["redaccion", "fonetica", "fonologia"],
    "Redacción":           ["redaccion"],
    "Retórica":            ["retorica"],
    "Etimología":          ["latin", "historia_castellano", "lexicografia"],
    "Comprensión Lectora": ["semantica", "literatura", "linguistica"],
    "Literatura":          ["literatura"],
    "Poesía":              ["literatura", "retorica"],
    "Ensayo":              ["redaccion", "sintaxis"],
    "Oratoria":            ["retorica", "psicolinguistica"],
    "Argumentación":       ["redaccion", "retorica", "sintaxis"],
}

STOPWORDS = {
    "que", "los", "las", "del", "con", "por", "para", "una", "uno",
    "este", "esta", "como", "más", "pero", "sus", "son", "sin", "muy",
    "sus", "del", "esa", "ese", "esos", "esas", "hay", "ser", "estar",
}

def tokenize(text):
    words = re.findall(r"[a-záéíóúñü]{3,}", (text or "").lower())
    return set(w for w in words if w not in STOPWORDS)

def extract_text(contenido):
    if not isinstance(contenido, dict):
        return ""
    parts = []
    for k in ("pregunta", "respuesta", "enunciado", "teoria", "ejemplo",
             "opciones", "respuesta_correcta", "retroalimentacion_adaptativa"):
        v = contenido.get(k)
        if isinstance(v, str):
            parts.append(v)
        elif isinstance(v, list):
            parts.extend(str(x) for x in v)
    return " ".join(parts)


def main():
    print("=" * 80)
    print("DIAGNÓSTICO DE MAPEO: CURSOS ↔ EJERCICIOS")
    print("=" * 80)
    print(f"Pool: {EjercicioLinguistico.objects.count()} ejercicios\n")

    # Pre-tokenizar pool
    print("Tokenizando pool...")
    pool = []
    for row in EjercicioLinguistico.objects.values(
        "id", "titulo", "categoria", "tipo", "nivel", "contenido"
    ):
        text = (row["titulo"] or "") + " " + extract_text(row["contenido"])
        pool.append({
            "id": row["id"], "titulo": row["titulo"] or "",
            "categoria": row["categoria"] or "",
            "nivel": row["nivel"], "tokens": tokenize(text),
        })
    print(f"  {len(pool)} ejercicios preparados\n")

    # Análisis por curso
    stats = {
        "cursos_tematicos": 0,
        "cursos_genericos": 0,
        "lecciones_con_match": 0,
        "lecciones_sin_match": 0,
        "lecciones_genericas": 0,
    }

    print("=" * 80)
    print("ANÁLISIS CURSO POR CURSO")
    print("=" * 80)

    for curso in Curso.objects.all().order_by("id"):
        lecciones = list(Leccion.objects.filter(modulo__curso=curso).order_by(
            "modulo__orden", "orden"
        ))
        cats = CURSO_CATEGORIAS.get(curso.titulo)

        print(f"\n[{curso.id:>2}] {curso.titulo}  ({curso.nivel}, {len(lecciones)} lecciones)")

        if not cats:
            stats["cursos_genericos"] += 1
            stats["lecciones_genericas"] += len(lecciones)
            print(f"     ⚠️  Genérico — sin categoría asignable, mapeo imposible")
            continue

        stats["cursos_tematicos"] += 1
        pool_filtrado = [p for p in pool if p["categoria"] in cats]
        print(f"     Categorías: {', '.join(cats)}  (pool: {len(pool_filtrado)})")

        # Analizar hasta 3 lecciones de muestra
        sample = [l for l in lecciones if len(l.contenido or "") > 80][:3]
        for lec in sample:
            lec_tokens = tokenize((lec.titulo or "") + " " + (lec.contenido or "")[:400])
            scored = []
            for ej in pool_filtrado:
                overlap = len(lec_tokens & ej["tokens"])
                if overlap >= 2:
                    scored.append((overlap, ej))
            scored.sort(key=lambda x: -x[0])

            if scored:
                stats["lecciones_con_match"] += 1
                print(f"     📖 '{lec.titulo[:55]}'")
                for score, ej in scored[:2]:
                    print(f"        score={score} [{ej['categoria']}] {ej['titulo'][:55]}")
            else:
                stats["lecciones_sin_match"] += 1
                print(f"     📖 '{lec.titulo[:55]}'  ❌ sin candidatos")

    # Resumen
    print("\n" + "=" * 80)
    print("RESUMEN")
    print("=" * 80)
    print(f"  Cursos temáticos (mapeables):    {stats['cursos_tematicos']}/27")
    print(f"  Cursos genéricos (no mapeables): {stats['cursos_genericos']}/27")
    print(f"  Lecciones con match (muestra):   {stats['lecciones_con_match']}")
    print(f"  Lecciones sin match (muestra):   {stats['lecciones_sin_match']}")
    print(f"  Lecciones genéricas totales:     {stats['lecciones_genericas']}")
    print()
    print("  ⚠️  Solo se analizan 3 lecciones de muestra por curso.")
    print("      El pool es B2-C1; incluso los cursos temáticos tendrán")
    print("      match parcial (redacción ↔ oraciones, sintaxis ↔ sintaxis, etc.)")
    print("      pero los temas como 'Poesía' o 'Oratoria' casi no tendrán match.")


if __name__ == "__main__":
    main()