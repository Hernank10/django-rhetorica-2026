"""Corrige el script _add_tarjeta_logros_ranking.py:
reemplaza el comentario Django {# ... #} por comentario HTML.
"""
from pathlib import Path

SCRIPT = Path("scripts/_add_tarjeta_logros_ranking.py")

if not SCRIPT.exists():
    print(f"[FAIL] No existe {SCRIPT}")
    raise SystemExit(1)

src = SCRIPT.read_text(encoding="utf-8")

# Buscar el comentario Django problematico (varias variantes)
import re
patron = re.compile(r'\{#\s*[^\n]*?Dos columnas[^\n]*?#\}', re.DOTALL)
m = patron.search(src)

if not m:
    print("[WARN] No se encontro el comentario {# ... Dos columnas ... #}")
    print("       Buscando otros {# ... #} en el script:")
    for mm in re.finditer(r'\{#[^#]*?#\}', src):
        print(f"  {mm.group(0)[:80]}")
    raise SystemExit(1)

original = m.group(0)
reemplazo = '<!-- Dos columnas: logros vs ranking -->'
src = src.replace(original, reemplazo)
SCRIPT.write_text(src, encoding="utf-8")

print(f"[OK] Comentario reemplazado:")
print(f"     Antes:  {original[:60]}")
print(f"     Despues: {reemplazo}")
print()
print(f"[OK] Script corregido. Ahora ejecuta:")
print(f"     E:\\PythonPortable_Django5\\python.exe scripts\\_add_tarjeta_logros_ranking.py")