"""
DIAGNOSTICO PRE-INTEGRACION DE LA GUIA EN /lectura/
Solo lectura. Encuentra los archivos que hay que modificar.
"""
import os, sys
from pathlib import Path
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.urls import get_resolver, URLPattern, URLResolver

print("=" * 78)
print("DIAGNOSTICO: integracion guia -> /lectura/")
print("=" * 78)

# [1] Guia
guia = Path("docs/GUIA_CERTIFICADOS.md")
print(f"\n[1] docs/GUIA_CERTIFICADOS.md: {'OK' if guia.exists() else 'FALTA'}")
if guia.exists():
    print(f"    {guia.stat().st_size} bytes")

# [2] markdown
try:
    import markdown
    print(f"[2] markdown: OK (v{markdown.__version__})")
except ImportError:
    print(f"[2] markdown: FALTA -> pip install markdown")

# [3] Vista de lectura
for path in ["core/views_lectura.py", "core/views.py"]:
    p = Path(path)
    if p.exists():
        content = p.read_text(encoding="utf-8", errors="replace")
        if "def indice" in content or "def lectura" in content:
            print(f"[3] Vista de lectura: {p}")
            # Ver si ya existe guia_certificados
            if "guia_certificados" in content:
                print(f"    -> YA existe funcion guia_certificados")
            else:
                print(f"    -> anadir funcion guia_certificados al final")
            break

# [4] URLs
for path in ["core/urls.py", "core/urls_lectura.py"]:
    p = Path(path)
    if p.exists():
        content = p.read_text(encoding="utf-8", errors="replace")
        if "lectura/" in content:
            print(f"[4] URLs de lectura: {p}")
            if "guia-certificados" in content:
                print(f"    -> YA existe ruta guia-certificados")
            else:
                print(f"    -> anadir path('lectura/guia-certificados/', ...)")
            break

# [5] Template indice
for path in [
    "templates/lectura/indice.html",
    "core/templates/lectura/indice.html",
    "templates/lectura/indice_lectura.html",
]:
    p = Path(path)
    if p.exists():
        print(f"[5] Template indice: {p}")
        break

# [6] Template base
for path in ["templates/base.html", "core/templates/base.html"]:
    p = Path(path)
    if p.exists():
        print(f"[6] Template base: {p}")
        break

# [7] URLs actuales de lectura
print("\n[7] URLs actuales de lectura:")
resolver = get_resolver()
def walk(patterns, prefix=""):
    for p in patterns:
        if isinstance(p, URLPattern):
            full = prefix + str(p.pattern)
            if "lectura" in full.lower() and "admin" not in full:
                print(f"    {full:<45} {p.name or '—'}")
        elif isinstance(p, URLResolver):
            walk(p.url_patterns, prefix + str(p.pattern))
walk(resolver.url_patterns)