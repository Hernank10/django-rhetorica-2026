"""Diagnostico: names reales de URLs de SRS y estudiante."""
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
                rows.append((full, p.name, p.callback.__module__))
        elif isinstance(p, URLResolver):
            ns = p.namespace or ""
            new_prefix = prefix + str(p.pattern) + (f"[{ns}]/" if ns else "")
            rows.extend(walk(p.url_patterns, new_prefix))
    return rows

rows = walk(resolver.url_patterns)

print("\n[1] URLs con 'srs' en el path o name:")
for full, name, mod in rows:
    if "srs" in full.lower() or "srs" in name.lower():
        print(f"  {full:<55} name={name:<30} mod={mod}")

print("\n[2] URLs con 'repaso' en el path o name:")
for full, name, mod in rows:
    if "repaso" in full.lower() or "repaso" in name.lower():
        print(f"  {full:<55} name={name:<30} mod={mod}")

print("\n[3] URLs con 'flashcard' en el path o name:")
for full, name, mod in rows:
    if "flashcard" in full.lower() or "flashcard" in name.lower():
        print(f"  {full:<55} name={name:<30} mod={mod}")

print("\n[4] URLs con 'estadisticas' en el path o name:")
for full, name, mod in rows:
    if "estadistic" in full.lower() or "estadistic" in name.lower():
        print(f"  {full:<55} name={name:<30} mod={mod}")

print("\n[5] URLs con 'ranking' en el path o name:")
for full, name, mod in rows:
    if "ranking" in full.lower() or "ranking" in name.lower():
        print(f"  {full:<55} name={name:<30} mod={mod}")

print("\n[6] URLs con 'logro' en el path o name:")
for full, name, mod in rows:
    if "logro" in full.lower() or "logro" in name.lower():
        print(f"  {full:<55} name={name:<30} mod={mod}")

print("\n[7] Namespaces disponibles:")
namespaces = set()
def find_ns(patterns, current=""):
    for p in patterns:
        if isinstance(p, URLResolver):
            ns = p.namespace
            if ns:
                namespaces.add(f"{current}{ns}" if not current else f"{current}:{ns}")
            find_ns(p.url_patterns, ns if not current else f"{current}:{ns}")
find_ns(resolver.url_patterns)
for ns in sorted(namespaces):
    print(f"  {ns}")

print("\n[8] Resolve /estudiante/srs/repaso/:")
from django.urls import resolve
m = resolve("/estudiante/srs/repaso/")
print(f"  view:      {m.func.__name__}")
print(f"  url_name:  {m.url_name}")
print(f"  namespace: {m.namespace or '(vacio)'}")
print(f"  app_name:  {getattr(m.func, 'app_name', 'n/a')}")