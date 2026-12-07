"""_diag_mi_ranking.py - Ortografia /estudiante/ranking/"""
import sys, re
from pathlib import Path

cwd = Path.cwd()
TPL = cwd / "core" / "templates" / "core" / "estudiante" / "mi_ranking.html"

if not TPL.exists():
    print(f"[FAIL] No existe {TPL}"); sys.exit(1)

raw = TPL.read_bytes()
txt = raw.decode("utf-8")
print(f"[INFO] {TPL.relative_to(cwd)}  ({len(raw)} bytes, {'CRLF' if b'\\r\\n' in raw else 'LF'})")

RESIDUALES = [
    ("RANK-01", "Que 4 dimensiones",                    "Qué 4 dimensiones"),
    ("RANK-02", "de mas peso",                          "de más peso"),
    ("RANK-03a","A mas respuestas correctas",           "A más respuestas correctas"),
    ("RANK-03b","correctas, mas arriba",                "correctas, más arriba"),
    ("RANK-04a","veras como tu posicion",               "verás cómo tu posición"),
    ("RANK-05", "Tu posicion depende",                  "Tu posición depende"),
    ("RANK-06", "determinan tu posicion",               "determinan tu posición"),
    ("RANK-07", "Precision en ejercicios",              "Precisión en ejercicios"),
    ("RANK-08", "fallas la mayoria",                    "fallas la mayoría"),
    ("RANK-09", "la mayoria de companeros",             "la mayoría de compañeros"),
    ("RANK-10", "Comprension Lectora",                  "Comprensión Lectora"),
    ("RANK-11", "del primer modulo",                    "del primer módulo"),
    ("RANK-12", "4a dimension",                         "4ª dimensión"),
    ("RANK-13", "los sabados",                          "los sábados"),
    ("RANK-14", "Si estas en 0",                        "Si estás en 0"),
    ("RANK-15", "Estas en el último cuartil",           "Estás en el último cuartil"),
    ("RANK-16", "aun no has respondido",                "aún no has respondido"),
    ("RANK-17", "también esta empezando",               "también está empezando"),
    ("RANK-18", "Su valor esta en motivar",             "Su valor está en motivar"),
    ("RANK-19", "te mantendrian en el fondo",           "te mantendrían en el fondo"),
    ("RANK-20", "Comparate con el promedio",            "Compárate con el promedio"),
    ("RANK-21", "Inscribete en 1 curso",                "Inscríbete en 1 curso"),
]

print(f"\n[1] Residuales en template\n")
print(f"  {'ID':<10} {'V':>3}  DESCRIPCION")
print(f"  {'-'*10} {'-'*3}  {'-'*45}")
total = 0
for rid, viejo, nuevo in RESIDUALES:
    n = txt.count(viejo)
    if n:
        print(f"  {rid:<10} {n:>3}  '{viejo[:55]}'")
        total += n
    else:
        frag = viejo.split()[0] if ' ' in viejo else viejo[:15]
        for m in re.finditer(r'.{0,30}' + re.escape(frag) + r'.{0,80}', txt, re.DOTALL):
            ctx = m.group(0).replace('\r', '\\r').replace('\n', '\\n')[:150]
            print(f"  {rid:<10}   0  '{viejo[:55]}'  [contexto: {ctx!r}]")
            break
        else:
            print(f"  {rid:<10}   0  '{viejo[:55]}'  [NO ENCONTRADO]")

print(f"\n  Total: {total}")