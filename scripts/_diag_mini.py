"""Mini-diagnostico: localizar URLconf y template del indice."""
from pathlib import Path

print("=" * 78)
print("MINI-DIAGNOSTICO")
print("=" * 78)

# [1] URLconf: donde esta name="indice"
print("\n[1] URLconf (donde esta 'indice'):")
for py in Path(".").rglob("*.py"):
    s = str(py)
    if "site-packages" in s or "migrations" in s or ".venv" in s:
        continue
    try:
        c = py.read_text(encoding="utf-8", errors="replace")
        if 'name="indice"' in c or "name='indice'" in c:
            print(f"    -> {py}")
        if "guia_certificados" in c:
            print(f"    -> {py} (ya tiene guia_certificados!)")
    except Exception:
        pass

# [2] Template del indice: donde hay un for con texto_detalle
print("\n[2] Template del indice (candidatos):")
for html in Path(".").rglob("*.html"):
    s = str(html)
    if "site-packages" in s or ".venv" in s:
        continue
    try:
        c = html.read_text(encoding="utf-8", errors="replace")
        if 'texto_detalle' in c and ("{% for" in c or "for " in c):
            print(f"    -> {html}")
        elif 'url \'indice\'' in c and "for" in c:
            print(f"    -> {html} (indice)")
    except Exception:
        pass

# [3] Estructura de templates
print("\n[3] Estructura de core/templates/:")
base = Path("core/templates")
if base.exists():
    for p in sorted(base.rglob("*.html")):
        rel = p.relative_to(base)
        # Solo mostrar lectura/* y base
        if "lectura" in str(rel) or rel.name == "base.html":
            print(f"    {rel}")
else:
    print("    core/templates/ no existe")