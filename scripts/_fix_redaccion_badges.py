"""_fix_redaccion_badges.py - Aplica filter tipo_label/categoria_label al template"""
import sys, re
from pathlib import Path

APPLY = "--apply" in sys.argv
TPL = Path("core/templates/core/redaccion/tecnicas.html")

raw = TPL.read_bytes()
txt = raw.decode("utf-8")
has_crlf = b"\r\n" in raw
print(f"[INFO] {TPL}  ({len(raw)} bytes, {'CRLF' if has_crlf else 'LF'})")

# 1. Asegurar {% load redaccion_extras %} (idempotente)
if "redaccion_extras" not in txt:
    m = re.search(r"{%\s*load\s+[^%]+%}", txt)
    if m:
        first_load = m.group(0)
        new_load = first_load.replace("%}", " redaccion_extras %}")
        txt = txt.replace(first_load, new_load, 1)
        print(f"  [LOAD] Añadido a {first_load.strip()}")
    else:
        txt = "{% load redaccion_extras %}\n" + txt
        print(f"  [LOAD] Añadido al inicio")
else:
    print(f"  [LOAD] Ya estaba presente")

cambios = 0

# 2. Badge tipo (tabla)
v = '{{ t.tipo_redaccion|default:"—" }}'
n = '{{ t.tipo_redaccion|tipo_label|default:"—" }}'
if txt.count(v):
    txt = txt.replace(v, n)
    print(f"  [OK] Badge tipo tabla: {txt.count(n)}x ahora con filtro")
    cambios += 1

# 3. Badge categoría (tabla)
v = '{{ t.categoria|default:"—" }}'
n = '{{ t.categoria|categoria_label|default:"—" }}'
if txt.count(v):
    txt = txt.replace(v, n)
    print(f"  [OK] Badge categoría tabla: {txt.count(n)}x ahora con filtro")
    cambios += 1

# 4. Dropdown option del tipo
v = '<option value="{{ t }}" {% if filtros.tipo == t %}selected{% endif %}>{{ t }}</option>'
n = '<option value="{{ t }}" {% if filtros.tipo == t %}selected{% endif %}>{{ t|tipo_label }}</option>'
if txt.count(v):
    txt = txt.replace(v, n)
    print(f"  [OK] Option dropdown tipo: {txt.count(n)}x ahora con filtro")
    cambios += 1

# 5. Dropdown option de categoría (si existe)
v = '<option value="{{ cat }}" {% if filtros.categoria == cat %}selected{% endif %}>{{ cat }}</option>'
n = '<option value="{{ cat }}" {% if filtros.categoria == cat %}selected{% endif %}>{{ cat|categoria_label }}</option>'
if txt.count(v):
    txt = txt.replace(v, n)
    print(f"  [OK] Option dropdown categoría: {txt.count(n)}x")
    cambios += 1

print()
if cambios == 0:
    print("[WARN] Nada aplicado")
elif not APPLY:
    print(f"[DRY-RUN] {cambios} cambios. Usa --apply.")
else:
    TPL.write_bytes(txt.encode("utf-8"))
    print(f"[APPLY] {cambios} cambios ({'CRLF preservado' if has_crlf else 'LF preservado'})")