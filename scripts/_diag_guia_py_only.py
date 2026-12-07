"""
_diag_guia_py_only.py
Busca el archivo .py hermano que contiene las strings de la guia de certificados.

Estrategia:
  1. Carga el arbol de imports de views_lectura.py (transitivo, hasta profundidad 3)
  2. Busca las palabras perdidas en TODOS los .py de core/
  3. Prioriza archivos que:
     a) Estan importados por views_lectura.py
     b) Contienen strings largos (>200 chars)
     c) Contienen multiples palabras perdidas

Solo lectura. NO modifica nada.
Genera: docs/DIAG_GUIA_PY_ONLY.md
"""
import os
import re
import ast
import sys
from pathlib import Path
from datetime import datetime
from collections import defaultdict, Counter

print("=" * 78)
print("BUSCADOR: strings de la guia en archivos .py hermanos")
print("=" * 78)

cwd = Path.cwd()
core_root = (cwd / "core").resolve()

if not core_root.is_dir():
    print(f"[FAIL] No existe {core_root}")
    sys.exit(1)

# ══════════════════════════════════════════════════════════════════
# Palabras perdidas (del diagnostico previo)
# ══════════════════════════════════════════════════════════════════
PALABRAS = {
    "codigo": 14,
    "verificacion": 9,
    "solucion": 5,
    "unico": 4,
    "certificacion": 4,
    "anadir": 2,
    "descripcion": 1,
    "tecnicos": 1,
    "emision": 1,
    "emitio": 1,
    "boton": 1,
    "digitos": 1,
    "catalogo": 1,
    "automatica": 1,
    "automaticos": 1,
    "envio": 1,
}

PATRON = re.compile(
    r"\b(" + "|".join(PALABRAS) + r")\b",
    re.IGNORECASE,
)

# Excluir
EXCLUDE_PARTS = {"migrations", "__pycache__", "venv", ".venv", "node_modules"}

print(f"\nPalabras a buscar: {len(PALABRAS)}")
for p, n in sorted(PALABRAS.items(), key=lambda x: -x[1])[:5]:
    print(f"  {p:<20} x{n}")
print(f"  ... y {len(PALABRAS) - 5} mas")


# ══════════════════════════════════════════════════════════════════
# GRAFO DE IMPORTS desde views_lectura.py
# ══════════════════════════════════════════════════════════════════
print(f"\n[1] Analizando imports de views_lectura.py")

view_lectura = core_root / "views_lectura.py"
if not view_lectura.exists():
    print(f"    [FAIL] No existe {view_lectura}")
    sys.exit(1)

def extraer_imports(py_path):
    """Devuelve lista de modulos importados (nombres completos)."""
    try:
        tree = ast.parse(py_path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return []

    modulos = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            # from X import Y, Z  -> X.Y, X.Z
            base = node.module or ""
            for alias in node.names:
                if alias.name == "*":
                    modulos.append(base)
                else:
                    modulos.append(f"{base}.{alias.name}" if base else alias.name)
        elif isinstance(node, ast.Import):
            # import X, Y
            for alias in node.names:
                modulos.append(alias.name)
    return modulos


def resolver_a_archivo(modulo, from_file):
    """Dado 'core.services.certificados', devuelve Path si existe."""
    # Caso 1: relativo al core_root
    partes = modulo.split(".")
    for corte in range(len(partes), 0, -1):
        sub = partes[:corte]
        candidato = core_root / Path(*sub).with_suffix(".py")
        if candidato.exists():
            return candidato
        # como paquete
        candidato = core_root / Path(*sub) / "__init__.py"
        if candidato.exists():
            return candidato
        # como submodulo
        candidato = core_root / Path(*sub)
        if candidato.is_dir():
            for py in candidato.glob("*.py"):
                if py.name != "__init__.py":
                    # No es exacto pero vale como "toca este paquete"
                    return py

    # Caso 2: relativo al directorio del archivo origen
    for corte in range(len(partes), 0, -1):
        sub = partes[:corte]
        candidato = from_file.parent / Path(*sub).with_suffix(".py")
        if candidato.exists():
            return candidato

    return None


# Import directo del archivo
imports_directos = extraer_imports(view_lectura)
archivos_importados = set()

for mod in imports_directos:
    f = resolver_a_archivo(mod, view_lectura)
    if f:
        archivos_importados.add(f.resolve())

print(f"    imports detectados: {len(imports_directos)}")
print(f"    resueltos a .py:    {len(archivos_importados)}")

# Imports transitivos (profundidad 3)
visitados = set(archivos_importados)
cola = list(archivos_importados)
profundidad = {f: 1 for f in archivos_importados}

for _ in range(3):
    nuevos = []
    for f in cola:
        if not f.exists():
            continue
        for mod in extraer_imports(f):
            if not mod.startswith("core.") and not mod.startswith("."):
                continue
            sub = resolver_a_archivo(mod, f)
            if sub and sub.resolve() not in visitados:
                visitados.add(sub.resolve())
                nuevos.append(sub.resolve())
                profundidad[sub.resolve()] = profundidad.get(f, 1) + 1
    cola = nuevos
    if not nuevos:
        break

print(f"    transitivos (d3):   {len(visitados)}")

# Mostrar los mas relevantes
print(f"\n    Archivos en el grafo (d1):")
for f in sorted(archivos_importados)[:20]:
    try:
        rel = f.relative_to(cwd)
    except ValueError:
        rel = f
    print(f"      {rel}")

# ══════════════════════════════════════════════════════════════════
# BUSQUEDA: palabras perdidas en TODOS los .py
# ══════════════════════════════════════════════════════════════════
print(f"\n[2] Buscando palabras perdidas en .py de core/...")

def es_excluido(py):
    return any(d in py.parts for d in EXCLUDE_PARTS)


def buscar_palabras_en_py(py_path):
    """
    Devuelve dict:
      {
        'hits': {palabra: [(lineno, line)]},
        'total': int,
        'palabras_distintas': set,
      }
    """
    try:
        text = py_path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return None

    lines = text.split("\n")
    hits = defaultdict(list)
    for lineno, line in enumerate(lines, 1):
        for m in PATRON.finditer(line):
            pal = m.group(1).lower()
            hits[pal].append((lineno, line.strip()))

    return {
        "hits": dict(hits),
        "total": sum(len(v) for v in hits.values()),
        "palabras_distintas": set(hits.keys()),
    }


# Recopilar stats por archivo
stats_por_archivo = {}
for py in core_root.rglob("*.py"):
    if es_excluido(py):
        continue
    r = buscar_palabras_en_py(py)
    if r and r["total"] > 0:
        try:
            rel = str(py.relative_to(cwd)).replace("\\", "/")
        except ValueError:
            rel = str(py)
        stats_por_archivo[py.resolve()] = {
            "rel": rel,
            "path": py.resolve(),
            "total": r["total"],
            "palabras": r["palabras_distintas"],
            "hits": r["hits"],
            "en_grafo": py.resolve() in visitados,
            "profundidad": profundidad.get(py.resolve(), 99),
        }

print(f"    archivos .py con hits: {len(stats_por_archivo)}")
print(f"    total apariciones:     {sum(s['total'] for s in stats_por_archivo.values())}")


# ══════════════════════════════════════════════════════════════════
# AST: strings largos (candidatos a "texto de la guia")
# ══════════════════════════════════════════════════════════════════
print(f"\n[3] Detectando strings largos (>200 chars) en .py...")

def extraer_strings_largos(py_path, min_len=200):
    """
    Devuelve lista de dicts:
      {lineno, end_lineno, length, preview, palabras_encontradas}
    """
    try:
        src = py_path.read_text(encoding="utf-8", errors="replace")
        tree = ast.parse(src)
    except Exception:
        return []

    resultados = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            if len(node.value) >= min_len:
                palabras_en = [p for p in PALABRAS if re.search(r"\b" + re.escape(p) + r"\b", node.value, re.I)]
                resultados.append({
                    "lineno": node.lineno,
                    "end_lineno": getattr(node, "end_lineno", node.lineno),
                    "length": len(node.value),
                    "preview": node.value[:120].replace("\n", " "),
                    "palabras_en": palabras_en,
                })
        elif isinstance(node, ast.JoinedStr):
            # f-strings: extraer solo los fragmentos constantes
            total_len = 0
            palabras_en = set()
            for sub in ast.walk(node):
                if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                    total_len += len(sub.value)
                    for p in PALABRAS:
                        if re.search(r"\b" + re.escape(p) + r"\b", sub.value, re.I):
                            palabras_en.add(p)
            if total_len >= min_len:
                resultados.append({
                    "lineno": node.lineno,
                    "end_lineno": getattr(node, "end_lineno", node.lineno),
                    "length": total_len,
                    "preview": "(f-string)",
                    "palabras_en": list(palabras_en),
                })
    return resultados


strings_largos_por_archivo = {}
for py in core_root.rglob("*.py"):
    if es_excluido(py):
        continue
    largos = extraer_strings_largos(py)
    if largos:
        try:
            rel = str(py.relative_to(cwd)).replace("\\", "/")
        except ValueError:
            rel = str(py)
        strings_largos_por_archivo[py.resolve()] = {
            "rel": rel,
            "path": py.resolve(),
            "strings": largos,
            "total_strings": len(largos),
            "max_len": max(s["length"] for s in largos),
            "en_grafo": py.resolve() in visitados,
        }

print(f"    archivos con strings largos: {len(strings_largos_por_archivo)}")


# ══════════════════════════════════════════════════════════════════
# RANKING de archivos candidatos
# ══════════════════════════════════════════════════════════════════
print(f"\n[4] Calculando ranking de candidatos")

candidatos = []

# Universo: union de archivos con hits y archivos con strings largos
universo = set(stats_por_archivo) | set(strings_largos_por_archivo)

for path in universo:
    info_palabras = stats_por_archivo.get(path, {})
    info_strings = strings_largos_por_archivo.get(path, {})

    n_palabras_distintas = len(info_palabras.get("palabras", set()))
    n_total_hits = info_palabras.get("total", 0)
    n_strings_largos = info_strings.get("total_strings", 0)
    max_len = info_strings.get("max_len", 0)
    en_grafo = info_palabras.get("en_grafo") or info_strings.get("en_grafo", False)

    # Score compuesto
    score = 0
    score += n_palabras_distintas * 10         # diversidad de palabras
    score += n_total_hits * 2                  # volumen de apariciones
    score += n_strings_largos * 5              # strings largos = mas sospechoso
    score += (max_len // 500)                  # strings gigantes
    if en_grafo:
        score += 50                             # bonus fuerte: importado por la vista

    try:
        rel = str(path.relative_to(cwd)).replace("\\", "/")
    except ValueError:
        rel = str(path)

    candidatos.append({
        "path": path,
        "rel": rel,
        "score": score,
        "n_palabras_distintas": n_palabras_distintas,
        "n_total_hits": n_total_hits,
        "n_strings_largos": n_strings_largos,
        "max_len": max_len,
        "en_grafo": en_grafo,
        "info_palabras": info_palabras,
        "info_strings": info_strings,
    })

candidatos.sort(key=lambda x: -x["score"])

print(f"    candidatos totales: {len(candidatos)}")
print(f"\n    TOP 10:")
print(f"    {'#':>3}  {'SCORE':>6}  {'PAL':>4}  {'HITS':>4}  {'STR':>4}  {'MAX':>6}  {'GRAFO':>5}  ARCHIVO")
print(f"    {'---':>3}  {'------':>6}  {'----':>4}  {'----':>4}  {'----':>4}  {'------':>6}  {'-----':>5}  {'-'*35}")
for i, c in enumerate(candidatos[:10], 1):
    g = "YES" if c["en_grafo"] else "no"
    print(f"    {i:>3}  {c['score']:>6}  {c['n_palabras_distintas']:>4}  "
          f"{c['n_total_hits']:>4}  {c['n_strings_largos']:>4}  "
          f"{c['max_len']:>6}  {g:>5}  {c['rel']}")

# ══════════════════════════════════════════════════════════════════
# DETALLE por candidato top
# ══════════════════════════════════════════════════════════════════
print(f"\n[5] Detalle de los 5 mejores candidatos")

for i, c in enumerate(candidatos[:5], 1):
    print(f"\n  {'='*74}")
    print(f"  CANDIDATO #{i}: {c['rel']}  (score={c['score']})")
    print(f"  {'='*74}")
    print(f"    en_grafo:          {c['en_grafo']}")
    print(f"    palabras distintas: {c['n_palabras_distintas']}")
    print(f"    total hits:         {c['n_total_hits']}")
    print(f"    strings largos:     {c['n_strings_largos']} (max {c['max_len']} chars)")

    # Palabras con contexto
    if c["info_palabras"].get("hits"):
        print(f"\n    Palabras encontradas:")
        for pal in sorted(c["info_palabras"]["hits"], key=lambda p: -len(c["info_palabras"]["hits"][p])):
            hits = c["info_palabras"]["hits"][pal]
            print(f"      {pal:<18} x{len(hits)}")
            for lineno, line in hits[:2]:
                print(f"        linea {lineno}: {line[:120]}")

    # Strings largos
    if c["info_strings"].get("strings"):
        print(f"\n    Strings largos:")
        for s in sorted(c["info_strings"]["strings"], key=lambda x: -x["length"])[:3]:
            print(f"      lineas {s['lineno']}-{s['end_lineno']} ({s['length']} chars)")
            print(f"        preview: {s['preview'][:100]}")
            if s["palabras_en"]:
                print(f"        palabras: {', '.join(s['palabras_en'][:8])}")


# ══════════════════════════════════════════════════════════════════
# VEREDICTO
# ══════════════════════════════════════════════════════════════════
print(f"\n[6] VEREDICTO")

if not candidatos:
    veredicto = "NO_ENCONTRADO"
    print(f"    [ALERTA] No se encontro ningun .py con las palabras.")
    print(f"    El texto NO esta en archivos .py.")
    print(f"    Siguiente paso: revisar BD (modelos), JSON, o el HTML renderizado con mas detalle.")
elif candidatos[0]["score"] < 50:
    veredicto = "DEBIL"
    print(f"    [DEBIL] Hay archivos con hits, pero scores bajos.")
    print(f"    Puede que el texto no este en .py, o este ofuscado.")
    print(f"    Revisar el top 5 manualmente antes de decidir.")
else:
    top = candidatos[0]
    veredicto = "FUERTE"
    print(f"    [FUERTE] Candidato principal:")
    print(f"      {top['rel']}")
    print(f"      score={top['score']}, palabras={top['n_palabras_distintas']}, "
          f"strings_largos={top['n_strings_largos']}, en_grafo={top['en_grafo']}")
    if len(candidatos) >= 2:
        gap = candidatos[0]["score"] - candidatos[1]["score"]
        print(f"      gap vs #2: {gap}")
        if gap < 30:
            print(f"      [WARN] gap pequeno, revisar #2 tambien: {candidatos[1]['rel']}")


# ══════════════════════════════════════════════════════════════════
# MARKDOWN
# ══════════════════════════════════════════════════════════════════
L = [
    "# Diagnostico: strings de la guia en .py hermanos",
    "",
    f"**Generado:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
    f"**Veredicto:** {veredicto}",
    f"**Candidatos analizados:** {len(candidatos)}",
    "",
    "---",
    "",
    "## Ranking de candidatos",
    "",
    "| # | Score | Palabras | Hits | Strings largos | Max len | En grafo | Archivo |",
    "|---|---|---|---|---|---|---|---|",
]
for i, c in enumerate(candidatos[:30], 1):
    g = "SI" if c["en_grafo"] else "no"
    L.append(f"| {i} | {c['score']} | {c['n_palabras_distintas']} | "
             f"{c['n_total_hits']} | {c['n_strings_largos']} | "
             f"{c['max_len']} | {g} | `{c['rel']}` |")

L += ["", "---", "", "## Detalle top 10", ""]
for i, c in enumerate(candidatos[:10], 1):
    L.append(f"### #{i} `{c['rel']}` — score {c['score']}")
    L.append("")
    L.append(f"- En grafo de imports: **{'SI' if c['en_grafo'] else 'no'}**")
    L.append(f"- Palabras distintas: **{c['n_palabras_distintas']}**")
    L.append(f"- Hits totales: **{c['n_total_hits']}**")
    L.append(f"- Strings largos: **{c['n_strings_largos']}** (max {c['max_len']} chars)")
    L.append("")

    if c["info_palabras"].get("hits"):
        L.append("**Palabras:**")
        for pal in sorted(c["info_palabras"]["hits"]):
            hits = c["info_palabras"]["hits"][pal]
            L.append(f"- `{pal}` x{len(hits)}")
            for lineno, line in hits[:2]:
                line_esc = line.replace("|", "\\|").replace("`", "'")[:150]
                L.append(f"  - L{lineno}: `{line_esc}`")
        L.append("")

    if c["info_strings"].get("strings"):
        L.append("**Strings largos:**")
        for s in sorted(c["info_strings"]["strings"], key=lambda x: -x["length"])[:5]:
            L.append(f"- L{s['lineno']}-{s['end_lineno']} ({s['length']} chars)")
            L.append(f"  - {s['preview'][:120]}")
            if s["palabras_en"]:
                L.append(f"  - Palabras: {', '.join(s['palabras_en'])}")
        L.append("")

L += ["---", "", "## Veredicto", ""]
if veredicto == "FUERTE":
    L.append(f"**Candidato principal:** `{candidatos[0]['rel']}`")
elif veredicto == "DEBIL":
    L.append("Scores bajos. Revisar manualmente.")
else:
    L.append("No encontrado. El texto NO esta en `.py`.")

OUT = cwd / "docs" / "DIAG_GUIA_PY_ONLY.md"
OUT.parent.mkdir(exist_ok=True)
OUT.write_text("\n".join(L), encoding="utf-8")
print(f"\n[7] Reporte: {OUT}")
print(f"           {OUT.stat().st_size} bytes, {len(L)} lineas")

# ══════════════════════════════════════════════════════════════════
# DUMP: extracto de los 3 mejores para revision manual
# ══════════════════════════════════════════════════════════════════
if candidatos:
    DUMP = cwd / "docs" / "DIAG_GUIA_PY_ONLY_extractos.txt"
    with DUMP.open("w", encoding="utf-8") as fh:
        for i, c in enumerate(candidatos[:3], 1):
            fh.write(f"\n{'='*70}\n#{i} {c['rel']} (score={c['score']})\n{'='*70}\n\n")
            try:
                lines = c["path"].read_text(encoding="utf-8", errors="replace").split("\n")
            except Exception:
                continue

            # Extraer ±15 lineas de cada hit
            lineas_mostrar = set()
            for pal, hits in c["info_palabras"].get("hits", {}).items():
                for lineno, _ in hits:
                    for offset in range(-5, 10):
                        ln = lineno + offset
                        if 0 < ln <= len(lines):
                            lineas_mostrar.add(ln)

            previa = 0
            for ln in sorted(lineas_mostrar):
                if previa and ln > previa + 1:
                    fh.write(f"  ... ({ln - previa - 1} lineas omitidas)\n")
                fh.write(f"  {ln:>4}: {lines[ln-1]}\n")
                previa = ln
    print(f"    Dump:    {DUMP}")
    print(f"           {DUMP.stat().st_size} bytes")

print()
print("=" * 78)
print(f"*** VEREDICTO: {veredicto} ***")
print("=" * 78)
if veredicto == "FUERTE":
    print(f"  Revisar: {candidatos[0]['rel']}")