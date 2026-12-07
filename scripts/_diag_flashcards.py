"""_diag_flashcards.py - Ortografia en los 3 templates de flashcards"""
import sys, re
from pathlib import Path

cwd = Path.cwd()
BASE = cwd / "core" / "templates" / "core" / "lectura"
TEMPLATES = [
    BASE / "flashcards_lectura.html",
    BASE / "flashcards_sesion.html",
    BASE / "flashcards_completado.html",
]

RESIDUALES = [
    ("FLA-01", "Como funcionan las flashcards",       "Cómo funcionan las flashcards"),
    ("FLA-02", "Como leer tu estado actual",          "Cómo leer tu estado actual"),
    ("FLA-03", "Como evoluciona una carta",           "Cómo evoluciona una carta"),
    ("FLA-04", "saber cuando la calificas",           "saber cuándo la calificas"),
    ("FLA-05", "Que es la carta que ves",             "Qué es la carta que ves"),
    ("FLA-06", "Por que el catálogo no es suficiente", "Por qué el catálogo no es suficiente"),
    ("FLA-07", "Repeticion espaciada",                "Repetición espaciada"),
    ("FLA-08a","Util para: ver",                      "Útil para: ver"),
    ("FLA-08b","Util para: repasar",                  "Útil para: repasar"),
    ("FLA-09", "Util para contextualizar",            "Útil para contextualizar"),
    ("FLA-10", "Cola dinamica",                       "Cola dinámica"),
    ("FLA-11", "Localizacion",                        "Localización"),
    ("FLA-12", "registra tu calificacion",            "registra tu calificación"),
    ("FLA-13", "se alargan de mas",                   "se alargan de más"),
    ("FLA-14", "sesiones maratonicas",                "sesiones maratónicas"),
    ("FLA-15", "que estas aprendiendo",               "que estás aprendiendo"),
    ("FLA-16", "Si no la sabias",                     "Si no la sabías"),
    ("FLA-17", "volveras a verla hoy",                "volverás a verla hoy"),
    ("FLA-18", "la veras mañana",                     "la verás mañana"),
    ("FLA-19", "hara el sistema",                     "hará el sistema"),
    ("FLA-20", "NO LA SABIA",                         "NO LA SABÍA"),
    ("FLA-21", "Volvera mañana",                      "Volverá mañana"),
    ("FLA-22", "LA SABIA",                            "LA SABÍA"),
    ("FLA-23", '"sabia / casi / no"',                 '"sabía / casi / no"'),
    ("FLA-24", 'siempre "La sabia"',                  'siempre "La sabía"'),
    ("FLA-25", "veras 100+ vencidas",                 "verás 100+ vencidas"),
    ("FLA-26", "te agobiara",                         "te agobiará"),
    ("FLA-27", "Al principio veras cartas",           "Al principio verás cartas"),
    ("FLA-28", "empezaras a ver",                     "empezarás a ver"),
    ("FLA-29", "Si si la sabias",                     "Si sí la sabías"),
    ("FLA-30", "quitartelas de encima",               "quitártelas de encima"),
]

contenidos = {}
for tpl in TEMPLATES:
    if tpl.exists():
        raw = tpl.read_bytes()
        contenidos[tpl] = raw.decode("utf-8")
        crlf = b"\r\n" in raw
        print(f"[INFO] {tpl.relative_to(cwd)}  ({len(raw)} bytes, {'CRLF' if crlf else 'LF'})")
    else:
        print(f"[FAIL] No existe {tpl}")

print(f"\n[1] Residuales por template\n")
print(f"  {'ID':<10} {'lectura':>8} {'sesion':>8} {'compl':>8}  '{'DESCRIPCION':<45}'")
print(f"  {'-'*10} {'-'*8} {'-'*8} {'-'*8}  {'-'*45}")

totales = {"lectura": 0, "sesion": 0, "compl": 0}
por_template = {"lectura": [], "sesion": [], "compl": []}

for rid, viejo, nuevo in RESIDUALES:
    n_lec = contenidos.get(TEMPLATES[0], "").count(viejo)
    n_ses = contenidos.get(TEMPLATES[1], "").count(viejo)
    n_com = contenidos.get(TEMPLATES[2], "").count(viejo)
    if n_lec or n_ses or n_com:
        print(f"  {rid:<10} {n_lec:>8} {n_ses:>8} {n_com:>8}  '{viejo[:55]}'")
        totales["lectura"] += n_lec
        totales["sesion"] += n_ses
        totales["compl"] += n_com
        if n_lec: por_template["lectura"].append((rid, viejo, nuevo))
        if n_ses: por_template["sesion"].append((rid, viejo, nuevo))
        if n_com: por_template["compl"].append((rid, viejo, nuevo))

print(f"\n  Totales: lectura={totales['lectura']}  sesion={totales['sesion']}  compl={totales['compl']}")

# Candidatos 0x
print(f"\n[2] Candidatos 0x (buscar contexto real)\n")
for rid, viejo, nuevo in RESIDUALES:
    total_hits = sum(contenidos[t].count(viejo) for t in contenidos)
    if total_hits == 0:
        frag = viejo.split()[0] if ' ' in viejo else viejo[:15]
        found = False
        for tpl, content in contenidos.items():
            for m in re.finditer(r'.{0,40}' + re.escape(frag) + r'.{0,80}', content, re.DOTALL):
                ctx = m.group(0).replace('\r', '\\r').replace('\n', '\\n')[:180]
                print(f"  [{rid}] en {tpl.name}: {ctx!r}")
                found = True
                break
            if found: break
        if not found:
            print(f"  [{rid}] '{viejo[:40]}' no aparece en ninguno")

# Mostrar esquema del fichar del fix
print(f"\n[3] Plan de fix\n")
print(f"  {'Template':<30} {'Cambios'}")
for nombre, fixes in por_template.items():
    print(f"  {nombre:<30} {len(fixes)}")