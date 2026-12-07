"""Mini-diagnostico: encontrar template de /estudiante/."""
import os, sys
from pathlib import Path
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

print("=" * 78)
print("MINI-DIAGNOSTICO: template de /estudiante/")
print("=" * 78)

# [1] Vista y template
from django.urls import get_resolver, URLPattern, URLResolver
resolver = get_resolver()

def walk(patterns, prefix=""):
    for p in patterns:
        if isinstance(p, URLPattern):
            full = prefix + str(p.pattern)
            if full.endswith("estudiante/") and p.name:
                print(f"\n[1] URL: {full}  name={p.name}  cb={getattr(p.callback, '__name__', '?')}")
                return p
        elif isinstance(p, URLResolver):
            walk(p.url_patterns, prefix + str(p.pattern))

walk(resolver.url_patterns)

# [2] Buscar templates de estudiante
print("\n[2] Templates en core/templates/core/estudiante/:")
base = Path("core/templates/core/estudiante")
if base.exists():
    for f in sorted(base.rglob("*.html")):
        print(f"    {f.relative_to('core/templates')}")
else:
    print("    (no existe)")

# [3] Buscar el template que renderiza '/estudiante/'
print("\n[3] Buscar 'def estudiante' o 'def dashboard' en views:")
for py in Path("core").rglob("views*.py"):
    try:
        c = py.read_text(encoding="utf-8", errors="replace")
        if "def estudiante" in c or "def dashboard" in c or "def inicio" in c:
            print(f"    {py}")
            # Encontrar el render()
            import re
            for m in re.finditer(r'render\(request,\s*["\']([^"\']+\.html)["\']', c):
                print(f"      render -> {m.group(1)}")
    except Exception:
        pass

# [4] Verificar URL guia_certificados
print("\n[4] URL guia_certificados disponible:")
from django.urls import reverse
try:
    url = reverse("lectura:guia_certificados")
    print(f"    [OK] {url}")
except Exception as e:
    print(f"    [FAIL] {e}")