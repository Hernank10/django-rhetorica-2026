"""
_fix_ortografia_v4_residuales.py
Corrige 4 palabras residuales que Fase 3 no incluyo:
  redaccion -> redacción, retorica -> retórica,
  retoricas -> retóricas, linguisticas -> lingüísticas
Dry-run por defecto. Idempotente.
"""
import sys, re, shutil, subprocess
from pathlib import Path
from datetime import datetime
from collections import Counter

print("=" * 78)
print("FASE 4a: RESIDUALES (redaccion, retorica, retoricas, linguisticas)")
print("=" * 78)

cwd = Path.cwd()
tpl_root = (cwd / "core" / "templates").resolve()
DRY_RUN = "--apply" not in sys.argv

DICC = {
    "redaccion":  "redacción",
    "retorica":   "retórica",
    "retoricas":  "retóricas",
    "retorico":   "retórico",
    "retoricos":  "retóricos",
    "linguisticas": "lingüísticas",
    "linguisticos": "lingüísticos",
}

PATRON = re.compile(
    r"\b(" + "|".join(sorted(DICC, key=len, reverse=True)) + r")\b",
    re.IGNORECASE,
)

RAW_TAGS = {"script", "style", "code", "pre"}

def procesar_texto_visible(texto):
    cambios = []
    def repl(m):
        original = m.group(1)
        low = original.lower()
        correcta = DICC[low]
        if original[0].isupper():
            correcta = correcta[0].upper() + correcta[1:]
        if original != correcta:
            cambios.append((original, correcta))
        return correcta
    nuevo = PATRON.sub(repl, texto)
    return nuevo, cambios


def procesar_html(html):
    out, cambios, i, n = [], [], 0, len(html)
    while i < n:
        if html[i] == "<":
            j = html.find(">", i)
            if j == -1:
                out.append(html[i:]); break
            tag = html[i:j+1]
            out.append(tag)
            m = re.match(r"<\s*(\w+)", tag)
            if m and m.group(1).lower() in RAW_TAGS and not tag.rstrip().endswith("/>"):
                name = m.group(1).lower()
                close = f"</{name}>"
                k = html.lower().find(close, j + 1)
                if k == -1:
                    out.append(html[j+1:]); break
                out.append(html[j+1:k+len(close)])
                i = k + len(close); continue
            i = j + 1; continue
        j = html.find("<", i)
        if j == -1: j = n
        nuevo, cmb = procesar_texto_visible(html[i:j])
        out.append(nuevo)
        cambios.extend(cmb)
        i = j
    return "".join(out), cambios

print(f"\n[1] Modo: {'DRY-RUN' if DRY_RUN else 'APLICAR'}")
backup_dir = cwd / "docs" / "backups" / datetime.now().strftime("%Y%m%d_%H%M%S")
if not DRY_RUN:
    backup_dir.mkdir(parents=True, exist_ok=True)
    print(f"    Backups: {backup_dir}")

total = 0
counter_global = Counter()
archivos_tocados = []

print(f"\n[2] Procesando...")
for f in sorted(tpl_root.rglob("*.html")):
    try:
        src = f.read_text(encoding="utf-8", errors="replace")
    except Exception:
        continue
    if 'id="tarjeta-' not in src and "id='tarjeta-" not in src:
        continue

    nuevo, cambios = procesar_html(src)
    if not cambios:
        continue

    rel = str(f.relative_to(tpl_root)).replace("\\", "/")
    counter = Counter(cambios)
    print(f"\n  [{rel}]  {len(cambios)} cambios")
    for (o, c), n in counter.most_common():
        print(f"    {o} -> {c}  (x{n})")

    total += len(cambios)
    for k, v in counter.items():
        counter_global[k] += v
    archivos_tocados.append(rel)

    if not DRY_RUN:
        bak = backup_dir / (f.name + ".bak")
        shutil.copy2(f, bak)
        f.write_text(nuevo, encoding="utf-8")

print(f"\n[3] Resumen")
print(f"    Archivos: {len(archivos_tocados)}")
print(f"    Cambios:  {total}")

if total == 0:
    print("\n    [SKIP] Nada que corregir (idempotente).")
    sys.exit(0)

if not DRY_RUN:
    print(f"\n[4] manage.py check")
    r = subprocess.run([sys.executable, "manage.py", "check"], capture_output=True, text=True)
    if r.returncode != 0:
        print(f"    [FAIL]"); print(r.stdout); sys.exit(1)
    print(f"    [OK] pasa")

print()
if DRY_RUN:
    print(f"*** DRY-RUN: {total} cambios pendientes (NO escrito) ***")
    print(f"    Aplicar: python scripts\\_fix_ortografia_v4_residuales.py --apply")
else:
    print(f"*** FASE 4a COMPLETADA: {total} CAMBIOS ***")