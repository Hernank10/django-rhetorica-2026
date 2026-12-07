"""Diagnostico: encontrar el template real de /pos/."""
import os
import sys
import re
import inspect
from pathlib import Path

sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()

from django.urls import resolve

print("=" * 78)
print("DIAGNOSTICO: template de /pos/")
print("=" * 78)

# ── 1. Ver la vista completa ──────────────────────────────────
match = resolve("/pos/")
print(f"\n[1] Vista: {match.func.__name__}")
print(f"    modulo: {match.func.__module__}")

try:
    src = inspect.getsource(match.func)
    print(f"\n    Codigo fuente completo:")
    print("    " + "-" * 74)
    for line in src.split("\n"):
        print(f"    {line}")
    print("    " + "-" * 74)
except Exception as e:
    print(f"    (no se pudo leer: {e})")

# ── 2. Buscar templates con 'pos' o 'morfosint' ──────────────
print(f"\n[2] Templates con 'pos' o 'morfosint' en el nombre:")
for html in Path("core/templates").rglob("*.html"):
    nombre = html.name.lower()
    if "pos" in nombre or "morfosint" in nombre or "analizador" in nombre:
        print(f"    {html}  ({html.stat().st_size} bytes)")

# ── 3. Buscar templates que contengan 'Distribucion POS' ────
print(f"\n[3] Templates con 'Distribucion POS' o 'Analizador morfosintactico':")
for html in Path("core/templates").rglob("*.html"):
    try:
        txt = html.read_text(encoding="utf-8", errors="replace")
        if "Distribucion POS" in txt or "Analizador morfosint" in txt or "spaCy" in txt:
            print(f"    {html}")
    except Exception:
        pass

# ── 4. Buscar el nombre del template en el codigo ───────────
print(f"\n[4] Referencias a 'pos' o 'morfosint' en archivos .py:")
for py in Path("core").rglob("*.py"):
    if "migrations" in str(py):
        continue
    try:
        txt = py.read_text(encoding="utf-8", errors="replace")
        if "pos_demo" in txt or "def demo" in txt:
            # Buscar el template
            import re
            for m in re.finditer(r'["\']([^"\']*pos[^"\']*\.html)["\']', txt):
                print(f"    {py}: template -> {m.group(1)}")
            for m in re.finditer(r'["\']([^"\']*morfosint[^"\']*\.html)["\']', txt):
                print(f"    {py}: template -> {m.group(1)}")
    except Exception:
        pass