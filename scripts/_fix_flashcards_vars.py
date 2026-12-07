"""_fix_flashcards_vars.py - Corrige variables Django con tildes"""
import sys, re
from pathlib import Path

APPLY = "--apply" in sys.argv
TPL = Path("core/templates/core/lectura/flashcards_lectura.html")

if not TPL.exists():
    print(f"[FAIL] No existe {TPL}"); sys.exit(1)

raw = TPL.read_bytes()
txt = raw.decode("utf-8")
has_crlf = b"\r\n" in raw
print(f"[INFO] {TPL}  ({len(raw)} bytes, {'CRLF' if has_crlf else 'LF'})")

MAPEO = [
    ("técnica", "tecnica"),
    ("número", "numero"),
    ("título", "titulo"),
    ("teoría", "teoria"),
    ("explicación", "explicacion"),
]

def fix_expr(m):
    expr = m.group(1)
    fixed = expr
    for viejo, nuevo in MAPEO:
        fixed = fixed.replace(viejo, nuevo)
    if fixed != expr:
        return f"{{{{ {fixed} }}}}"
    return m.group(0)

antes_rotas = len(re.findall(r"\{\{[^}]*[áéíóúñÁÉÍÓÚÑ][^}]*\}\}", txt))
print(f"Variables rotas antes: {antes_rotas}")

txt_new = re.sub(r"\{\{\s*([^}]+?)\s*\}\}", fix_expr, txt)

despues_rotas = len(re.findall(r"\{\{[^}]*[áéíóúñÁÉÍÓÚÑ][^}]*\}\}", txt_new))
print(f"Variables rotas después: {despues_rotas}")

if antes_rotas > 0:
    print("\n[Preview]")
    for m_old, m_new in zip(re.finditer(r"\{\{\s*([^}]+?)\s*\}\}", txt),
                             re.finditer(r"\{\{\s*([^}]+?)\s*\}\}", txt_new)):
        if m_old.group(0) != m_new.group(0):
            line_no = txt[:m_old.start()].count('\n') + 1
            print(f"  L{line_no}: {m_old.group(0)!r} -> {m_new.group(0)!r}")

print()
if not APPLY:
    print(f"[DRY-RUN] {antes_rotas - despues_rotas} variables. Usa --apply.")
else:
    TPL.write_bytes(txt_new.encode("utf-8"))
    print(f"[APPLY] {antes_rotas - despues_rotas} variables corregidas ({'CRLF preservado' if has_crlf else 'LF preservado'})")