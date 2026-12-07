"""_fix_mis_logros.py - Ortografia + tabla hardcoded /estudiante/logros/ (bytes-safe)"""
import sys
from pathlib import Path

APPLY = "--apply" in sys.argv
TPL = Path("core/templates/core/estudiante/mis_logros.html")

if not TPL.exists():
    print(f"[FAIL] No existe {TPL}"); sys.exit(1)

raw = TPL.read_bytes()
txt = raw.decode("utf-8")
has_crlf = b"\r\n" in raw
print(f"[INFO] {TPL}  ({len(raw)} bytes, {'CRLF' if has_crlf else 'LF'})")

FIXES = [
    # Ortográficos (9)
    ("LOG-01",  "posicion en el",              "posición en el"),
    ("LOG-02a", "Cuantos mas logros",          "Cuántos más logros"),
    ("LOG-02b", "mas arriba estaras",          "más arriba estarás"),
    ("LOG-03",  "Posicion global",             "Posición global"),
    ("LOG-04a", "Como ganar puntos",           "Cómo ganar puntos"),
    ("LOG-04b", "mas rápido",                  "más rápido"),
    ("LOG-05",  "repasandolas",                "repasándolas"),
    ("LOG-06",  "automaticamente",             "automáticamente"),
    ("LOG-07",  "clasificacion",               "clasificación"),
    # Datos: tabla hardcoded (500 -> 50, 900 -> 100)
    ("DATA-01", 'rounded-0">500</span>',       'rounded-0">50</span>'),
    ("DATA-02", 'rounded-0">900</span>',       'rounded-0">100</span>'),
    ("DATA-03", "hasta 900 pts",               "hasta 100 pts"),
]

print(f"FIX mis_logros.html  [{'APPLY' if APPLY else 'DRY-RUN'}]")
print("=" * 78)

aplicados = 0
for rid, viejo, nuevo in FIXES:
    n = txt.count(viejo)
    if n:
        txt = txt.replace(viejo, nuevo)
        print(f"  [{rid}] {n}x  '{viejo[:45]}' -> '{nuevo[:45]}'")
        aplicados += n
    else:
        print(f"  [{rid}] 0x  '{viejo[:45]}'")

print()
if aplicados == 0:
    print("[WARN] Nada aplicado")
elif not APPLY:
    print(f"[DRY-RUN] {aplicados} cambios. Usa --apply.")
else:
    TPL.write_bytes(txt.encode("utf-8"))
    print(f"[APPLY] {aplicados} cambios. File: {TPL.stat().st_size} bytes")
    if has_crlf and b"\r\n" in txt.encode("utf-8"):
        print("[OK] CRLF preservado")
    else:
        print("[WARN] CRLF se perdio!")