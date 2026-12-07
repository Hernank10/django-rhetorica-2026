"""_fix_flashcards.py - Fix /lectura/flashcards/lectura (bytes-safe, CRLF)"""
import sys
from pathlib import Path

APPLY = "--apply" in sys.argv
TPL = Path("core/templates/core/lectura/flashcards_lectura.html")

if not TPL.exists():
    print(f"[FAIL] No existe {TPL}"); sys.exit(1)

raw = TPL.read_bytes()
txt = raw.decode("utf-8")
has_crlf = b"\r\n" in raw
print(f"[INFO] {TPL}  ({len(raw)} bytes, {'CRLF' if has_crlf else 'LF'})")

FIXES = [
    ("FLA-02", "Como leer tu estado actual",       "Cómo leer tu estado actual"),
    ("FLA-03", "Como evoluciona una carta",        "Cómo evoluciona una carta"),
    ("FLA-04", "<em>cuando</em> la calificas",     "<em>cuándo</em> la calificas"),
    ("FLA-05", "Que es la carta que ves",          "Qué es la carta que ves"),
    ("FLA-06", "Por que el catálogo no es suficiente", "Por qué el catálogo no es suficiente"),
    ("FLA-07", "Repeticion espaciada",             "Repetición espaciada"),
    ("FLA-08", "Util para:",                       "Útil para:"),
    ("FLA-10", "Cola dinamica",                    "Cola dinámica"),
    ("FLA-11", "Localizacion",                     "Localización"),
    ("FLA-12", "registra tu calificacion",         "registra tu calificación"),
    ("FLA-13", "se alargan de mas",                "se alargan de más"),
    ("FLA-14", "sesiones maratonicas",             "sesiones maratónicas"),
    ("FLA-15", "que estas aprendiendo",            "que estás aprendiendo"),
    ("FLA-16", "Si no la sabias",                  "Si no la sabías"),
    ("FLA-17", "volveras a verla hoy",             "volverás a verla hoy"),
    ("FLA-18", "la veras mañana",                  "la verás mañana"),
    ("FLA-19", "hara el sistema",                  "hará el sistema"),
    ("FLA-21", "Volvera mañana",                   "Volverá mañana"),
    ("FLA-23", '"sabia / casi / no"',              '"sabía / casi / no"'),
    ("FLA-24", 'siempre "La sabia"',               'siempre "La sabía"'),
    ("FLA-25", "veras 100+ vencidas",              "verás 100+ vencidas"),
    ("FLA-26", "te agobiara",                      "te agobiará"),
    ("FLA-27", "Al principio veras cartas",        "Al principio verás cartas"),
    ("FLA-28", "empezaras a ver",                  "empezarás a ver"),
    ("FLA-29", "Si si la sabias",                  "Si sí la sabías"),
    ("FLA-30", "quitartelas de encima",            "quitártelas de encima"),
]

print(f"FIX flashcards_lectura  [{'APPLY' if APPLY else 'DRY-RUN'}]")
print("=" * 78)

aplicados = 0
for rid, viejo, nuevo in FIXES:
    n = txt.count(viejo)
    if n:
        txt = txt.replace(viejo, nuevo)
        print(f"  [{rid}] {n}x  '{viejo[:50]}'")
        aplicados += n
    else:
        print(f"  [{rid}] 0x  '{viejo[:50]}'")

print()
if aplicados == 0:
    print("[WARN] Nada aplicado")
elif not APPLY:
    print(f"[DRY-RUN] {aplicados} cambios. Usa --apply.")
else:
    TPL.write_bytes(txt.encode("utf-8"))
    print(f"[APPLY] {aplicados} cambios ({'CRLF preservado' if has_crlf else 'LF'})")