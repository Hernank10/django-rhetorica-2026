"""_fix_flashcards_v2.py - FLA-09 + FLA-20/22 (case-insensitive)"""
import sys, re
from pathlib import Path

APPLY = "--apply" in sys.argv
TPL = Path("core/templates/core/lectura/flashcards_lectura.html")

raw = TPL.read_bytes()
txt = raw.decode("utf-8")
has_crlf = b"\r\n" in raw
print(f"[INFO] {TPL}  ({len(raw)} bytes, {'CRLF' if has_crlf else 'LF'})")
print(f"FIX flashcards v2  [{'APPLY' if APPLY else 'DRY-RUN'}]")
print("=" * 78)

aplicados = 0

# FLA-09
n = txt.count("Util para contextualizar")
if n:
    txt = txt.replace("Util para contextualizar", "Útil para contextualizar")
    print(f"  [FLA-09] {n}x  'Util para contextualizar'")
    aplicados += n
else:
    print(f"  [FLA-09] 0x")

# FLA-20/22 con regex case-insensitive para 'La sabia' / 'No la sabia'
# (evita tocar 'sabía' ya corregidos ni 'sabía / casi / no')
for patron, nuevo, rid in [
    (r'No la sabia\b', 'No la sabía', 'FLA-20'),
    (r'(?<![Ss]iempre\s")(?<!")La sabia\b', 'La sabía', 'FLA-22'),
]:
    matches = list(re.finditer(patron, txt))
    if matches:
        for m in matches:
            ctx = m.group(0)
            print(f"  [{rid}] {ctx!r} -> {nuevo!r}")
        txt = re.sub(patron, nuevo, txt)
        aplicados += len(matches)
    else:
        print(f"  [{rid}] 0x")

print()
if aplicados == 0:
    print("[WARN] Nada aplicado")
elif not APPLY:
    print(f"[DRY-RUN] {aplicados} cambios. Usa --apply.")
else:
    TPL.write_bytes(txt.encode("utf-8"))
    print(f"[APPLY] {aplicados} cambios ({'CRLF preservado' if has_crlf else 'LF'})")