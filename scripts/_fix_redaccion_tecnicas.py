"""_fix_redaccion_tecnicas.py - Ortografia /redaccion/tecnicas/ (bytes-safe, preserva LF)"""
import sys, re
from pathlib import Path

APPLY = "--apply" in sys.argv
TPL = Path("core/templates/core/redaccion/tecnicas.html")

if not TPL.exists():
    print(f"[FAIL] No existe {TPL}"); sys.exit(1)

raw = TPL.read_bytes()
txt = raw.decode("utf-8")
has_crlf = b"\r\n" in raw
print(f"[INFO] {TPL}  ({len(raw)} bytes, {'CRLF' if has_crlf else 'LF'})")

# Fixes literales
LITERAL = [
    ("RED-01", "estructura sintactica",             "estructura sintáctica"),
    ("RED-02", "una oracion, un parrafo",           "una oración, un párrafo"),
    ("RED-03", "El catálogo esta organizado",       "El catálogo está organizado"),
    ("RED-04", "Por tipo de construccion",          "Por tipo de construcción"),
    ("RED-05", "Parrafos (técnicas 13-120)",        "Párrafos (técnicas 13-120)"),
    ("RED-06", "parrafos cortos",                   "párrafos cortos"),
    ("RED-07", "subordinacion avanzada",            "subordinación avanzada"),
    ("RED-08", "exposicion especializada",          "exposición especializada"),
    ("RED-09", "Como usar el catálogo",             "Cómo usar el catálogo"),
    ("RED-10", "solo parrafos argumentativos",      "solo párrafos argumentativos"),
    ("RED-11", "si estas empezando",                "si estás empezando"),
    ("RED-13", "dentro de su categoria",            "dentro de su categoría"),
    ("RED-14", "Alterna teoria y práctica",         "Alterna teoría y práctica"),
    ("RED-16", "<strong>oracion</strong>",          "<strong>oración</strong>"),
    ("RED-17", "<strong>parrafo</strong>",          "<strong>párrafo</strong>"),
]

# Fixes con regex (multi-linea)
REGEX = [
    ("RED-12", r"menos\s+a mas complejas",               "menos a más complejas"),
    ("RED-15", r"luego\s+práctica\s+en el taller",       "luego practica en el taller"),
    ("RED-18", r"evaluan\s+morfosintacticamente",        "evalúan morfosintácticamente"),
]

print(f"FIX redaccion/tecnicas  [{'APPLY' if APPLY else 'DRY-RUN'}]")
print("=" * 78)

aplicados = 0

print(f"\n[Literales]")
for rid, viejo, nuevo in LITERAL:
    n = txt.count(viejo)
    if n:
        txt = txt.replace(viejo, nuevo)
        print(f"  [{rid}] {n}x  '{viejo[:50]}'")
        aplicados += n
    else:
        print(f"  [{rid}] 0x  '{viejo[:50]}'")

print(f"\n[Regex]")
for rid, patron, nuevo in REGEX:
    matches = list(re.finditer(patron, txt))
    if matches:
        print(f"  [{rid}] {len(matches)}x  '{patron[:50]}'")
        for m in matches[:1]:
            ctx = m.group(0).replace('\r', '\\r').replace('\n', '\\n')
            print(f"        match: {ctx!r}")
        txt = re.sub(patron, nuevo, txt)
        aplicados += len(matches)
    else:
        print(f"  [{rid}] 0x  '{patron[:50]}'")

print()
if aplicados == 0:
    print("[WARN] Nada aplicado")
elif not APPLY:
    print(f"[DRY-RUN] {aplicados} cambios. Usa --apply.")
else:
    TPL.write_bytes(txt.encode("utf-8"))
    print(f"[APPLY] {aplicados} cambios ({'CRLF preservado' if has_crlf else 'LF preservado'})")