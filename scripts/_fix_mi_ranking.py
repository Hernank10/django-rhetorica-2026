"""_fix_mi_ranking.py - Fix ortografia /estudiante/ranking/ (bytes-safe)"""
import sys
from pathlib import Path

APPLY = "--apply" in sys.argv
TPL = Path("core/templates/core/estudiante/mi_ranking.html")

if not TPL.exists():
    print(f"[FAIL] No existe {TPL}"); sys.exit(1)

raw = TPL.read_bytes()
txt = raw.decode("utf-8")
has_crlf = b"\r\n" in raw
print(f"[INFO] {TPL}  ({len(raw)} bytes, {'CRLF' if has_crlf else 'LF'})")

FIXES = [
    ("RANK-01",  "Que 4 dimensiones",           "Qué 4 dimensiones"),
    ("RANK-02",  "de mas peso",                 "de más peso"),
    ("RANK-03a", "A mas respuestas correctas",  "A más respuestas correctas"),
    ("RANK-03b", "correctas, mas arriba",       "correctas, más arriba"),
    ("RANK-04a", "veras como tu posicion",      "verás cómo tu posición"),
    ("RANK-05",  "Tu posicion depende",         "Tu posición depende"),
    ("RANK-06",  "determinan tu posicion",      "determinan tu posición"),
    ("RANK-07",  "Precision en ejercicios",     "Precisión en ejercicios"),
    ("RANK-08",  "fallas la mayoria",           "fallas la mayoría"),
    ("RANK-09",  "la mayoria de companeros",    "la mayoría de compañeros"),
    ("RANK-10",  "Comprension Lectora",         "Comprensión Lectora"),
    ("RANK-11",  "del primer modulo",           "del primer módulo"),
    ("RANK-12",  "4a dimension",                "4ª dimensión"),
    ("RANK-13",  "los sabados",                 "los sábados"),
    ("RANK-14",  "Si estas en 0",               "Si estás en 0"),
    ("RANK-15",  "Estas en el <strong>",        "Estás en el <strong>"),
    ("RANK-16",  "aun no has respondido",       "aún no has respondido"),
    ("RANK-17",  "también esta empezando",      "también está empezando"),
    ("RANK-19",  "te mantendrian en el fondo",  "te mantendrían en el fondo"),
    ("RANK-20",  "Comparate con el promedio",   "Compárate con el promedio"),
    ("RANK-21",  "Inscribete en 1 curso",       "Inscríbete en 1 curso"),
]

print(f"FIX mi_ranking  [{'APPLY' if APPLY else 'DRY-RUN'}]")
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
    print(f"[APPLY] {aplicados} cambios ({'CRLF preservado' if has_crlf else 'LF preservado'})")