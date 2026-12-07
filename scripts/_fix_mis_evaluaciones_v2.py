"""_fix_mis_evaluaciones_v2.py - Fix completo /estudiante/evaluaciones/ + SUB-01 multi-template"""
import sys, re
from pathlib import Path

APPLY = "--apply" in sys.argv
cwd = Path.cwd()
ESTUDIANTE_DIR = cwd / "core" / "templates" / "core" / "estudiante"
EVAL_TPL = ESTUDIANTE_DIR / "mis_evaluaciones.html"

# Fixes literales exclusivos de mis_evaluaciones.html (EVAL-01 va por regex aparte)
FIXES_EVAL = [
    ("EVAL-02", "que estas inscrito",           "que estás inscrito"),
    ("EVAL-03", "aun no has hecho",             "aún no has hecho"),
    ("EVAL-04", "Como aprovechar",              "Cómo aprovechar"),
    ("EVAL-05", "el modulo primero",            "el módulo primero"),
    ("EVAL-06", "práctica con los ejercicios",  "practica con los ejercicios"),
    ("EVAL-07", "dice que concepto",            "dice qué concepto"),
    ("EVAL-08", "no estas inscrito",            "no estás inscrito"),
    ("EVAL-09", "ningun curso",                 "ningún curso"),
]

print("=" * 78)
print(f"FIX mis_evaluaciones v2  [{'APPLY' if APPLY else 'DRY-RUN'}]")
print("=" * 78)

# =====================================================================
# [1] mis_evaluaciones.html
# =====================================================================
if not EVAL_TPL.exists():
    print(f"[FAIL] No existe {EVAL_TPL}"); sys.exit(1)

raw = EVAL_TPL.read_bytes()
txt = raw.decode("utf-8")
has_crlf = b"\r\n" in raw
print(f"\n{EVAL_TPL.relative_to(cwd)}  ({len(raw)} bytes, {'CRLF' if has_crlf else 'LF'})")

cambios_eval = 0

# EVAL-01: regex que tolera saltos, indentacion y tags <strong>/<em> entre palabras
pat01 = re.compile(r"(cierran.{0,100}?cada.{0,100}?)modulo(s?)\b", re.DOTALL)
matches01 = list(pat01.finditer(txt))
if matches01:
    print(f"  [EVAL-01] {len(matches01)} match(es) con regex")
    for m in matches01:
        ctx = m.group(0).replace('\r', '\\r').replace('\n', '\\n')[:100]
        print(f"           {ctx!r}")
    txt = pat01.sub(lambda m: m.group(1) + "módulo" + m.group(2), txt)
    cambios_eval += len(matches01)
else:
    print(f"  [EVAL-01] 0x  no encontrado ni con regex")
    for m in re.finditer(r".{0,30}cierran.{0,100}", txt, re.DOTALL):
        ctx = m.group(0).replace('\r', '\\r').replace('\n', '\\n')
        print(f"           contexto: {ctx!r}")

# EVAL-02..09
for rid, viejo, nuevo in FIXES_EVAL:
    n = txt.count(viejo)
    if n:
        txt = txt.replace(viejo, nuevo)
        print(f"  [{rid}] {n}x  '{viejo[:45]}'")
        cambios_eval += n
    else:
        print(f"  [{rid}] 0x  '{viejo[:45]}'")

if cambios_eval and APPLY:
    EVAL_TPL.write_bytes(txt.encode("utf-8"))
    print(f"  [APPLY] {cambios_eval} cambios escritos")

# =====================================================================
# [2] SUB-01 en TODOS los templates del estudiante
# =====================================================================
print(f"\n[2] SUB-01: 'Como obtener, verificar' en todos los templates")
templates_con_sub = []
total_sub = 0

for p in sorted(ESTUDIANTE_DIR.glob("*.html")):
    p_raw = p.read_bytes()
    p_txt = p_raw.decode("utf-8")
    n = p_txt.count("Como obtener, verificar")
    if n:
        print(f"  {p.name}: {n}x")
        templates_con_sub.append(p)
        if APPLY:
            p_txt_new = p_txt.replace("Como obtener, verificar", "Cómo obtener, verificar")
            p.write_bytes(p_txt_new.encode("utf-8"))
        total_sub += n

if not templates_con_sub:
    print("  (ninguno)")

# =====================================================================
# Resumen
# =====================================================================
print()
total = cambios_eval + total_sub
if total == 0:
    print("[WARN] Nada aplicado")
elif not APPLY:
    print(f"[DRY-RUN] {total} cambios se aplicarian. Usa --apply.")
else:
    print(f"[APPLY] {total} cambios aplicados ({cambios_eval} eval + {total_sub} SUB-01)")

    # Sanity re-read
    leftovers = []
    re_txt = EVAL_TPL.read_bytes().decode("utf-8")
    for pat in ["cierran cada modulo", "que estas inscrito", "aun no has hecho",
                "Como aprovechar", "el modulo primero", "práctica con los ejercicios",
                "dice que concepto", "no estas inscrito", "ningun curso"]:
        if pat in re_txt:
            leftovers.append(f"EVAL in {EVAL_TPL.name}: {pat!r}")
    for p in templates_con_sub:
        if "Como obtener, verificar" in p.read_bytes().decode("utf-8"):
            leftovers.append(f"SUB-01 in {p.name}")

    if leftovers:
        print(f"\n[WARN] Quedan patrones sin corregir:")
        for l in leftovers: print(f"  {l}")
    else:
        print(f"\n[OK] Re-lectura: todos los patrones corregidos")