"""Diagnostico: names reales de URLs del estudiante y recursos."""
import os
import sys
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()

from django.urls import get_resolver, URLPattern, URLResolver

print("=" * 78)
print("NAMES REALES DE URLs")
print("=" * 78)

resolver = get_resolver()

def walk(patterns, prefix=""):
    rows = []
    for p in patterns:
        if isinstance(p, URLPattern):
            full = prefix + str(p.pattern)
            if p.name:
                rows.append((full, p.name))
        elif isinstance(p, URLResolver):
            ns = p.namespace or ""
            new_prefix = prefix + str(p.pattern) + (f"[{ns}]/" if ns else "")
            rows.extend(walk(p.url_patterns, new_prefix))
    return rows

rows = walk(resolver.url_patterns)

# Buscar:
# 1) URLs de "cursos" del estudiante
# 2) URLs de "recursos" (ver detalle)
print("\n[1] URLs con 'curso' en el path o name:")
for full, name in rows:
    if "curso" in full.lower() or "curso" in name.lower():
        print(f"  {full:<55} name={name}")

print("\n[2] URLs con 'recursos' en el path o name:")
for full, name in rows:
    if "recurso" in full.lower() or "recurso" in name.lower():
        print(f"  {full:<55} name={name}")

print("\n[3] Namespaces disponibles:")
namespaces = set()
def find_ns(patterns, current=""):
    for p in patterns:
        if isinstance(p, URLResolver):
            ns = p.namespace
            if ns:
                namespaces.add(f"{current}{ns}")
            find_ns(p.url_patterns, f"{current}{ns}:" if ns else current)
find_ns(resolver.url_patterns)
for ns in sorted(namespaces):
    print(f"  {ns}")

# 4) Verificar cual es el template real de /recursos/
print("\n[4] Template de /recursos/:")
from django.urls import resolve
match = resolve("/recursos/")
print(f"  view:     {match.func}")
print(f"  name:     {match.url_name}")
print(f"  namespace: {match.namespace}")

# Buscar el render()
import inspect
try:
    src = inspect.getsource(match.func)
    import re
    renders = re.findall(r'render\(request,\s*["\']([^"\']+)["\']', src)
    if renders:
        print(f"  render:   {renders}")
except Exception as e:
    print(f"  (no se pudo leer el codigo: {e})")