"""_fix_mis_evaluaciones.py - Fix ortografia/redaccion /estudiante/evaluaciones/ (bytes-safe)"""
import sys
from pathlib import Path

APPLY = "--apply" in sys.argv
cwd = Path.cwd()
TPL  = cwd / "core" / "templates" / "core" / "estudiante" / "mis_evaluaciones.html"
BASE = cwd / "core" / "templates" / "core" / "estudiante" / "base.html"

FIXES = {
    "core/templates/core/estudiante/mis_evaluaciones.html": [
        ("EVAL-01", "cierran cada modulo",          "cierran cada módulo"),
        ("EVAL-02", "que estas inscrito",           "que estás inscrito"),
        ("EVAL-03", "aun no has hecho",             "aún no has hecho"),
        ("EVAL-04", "Como aprovechar",              "Cómo aprovechar"),
        ("EVAL-05", "el modulo primero",            "el módulo primero"),
        ("EVAL-06", "práctica con los ejercicios",  "practica con los ejercicios"),
        ("EVAL-07", "dice que concepto",            "dice qué concepto"),
        ("EVAL-08", "no estas inscrito",            "no estás inscrito"),
        ("EVAL-09", "ningun curso",                 "ningún curso"),
    ],
    "core/templates/core/estudiante/base.html": [
        ("SUB-01",  "Como obtener, verificar",      "Cómo obtener, verificar"),
    ],
}

print(f"FIX mis_evaluaciones  [{'APPLY' if APPLY else 'DRY-RUN'}]")
print("=" * 78)

total = 0
for relpath, fixes in FIXES.items():
    p = cwd / relpath
    if not p.exists():
        print(f"\n[WARN] No existe {relpath} — skip"); continue
    raw = p.read_bytes()
    txt = raw.decode("utf-8")
    has_crlf = b"\r\n" in raw

    print(f"\n{p.relative_to(cwd)}  ({len(raw)} bytes, {'CRLF' if has_crlf else 'LF'})")
    cambios = 0
    for rid, viejo, nuevo in fixes:
        n = txt.count(viejo)
        if n:
            txt = txt.replace(viejo, nuevo)
            print(f"  [{rid}] {n}x  '{viejo[:45]}'")
            cambios += n
        else:
            print(f"  [{rid}] 0x  '{viejo[:45]}'")

    if cambios and APPLY:
        p.write_bytes(txt.encode("utf-8"))
        print(f"  [APPLY] {cambios} cambios escritos ({'CRLF preservado' if has_crlf else 'LF preservado'})")
    total += cambios

print()
if total == 0:
    print("[WARN] Nada aplicado")
elif not APPLY:
    print(f"[DRY-RUN] {total} cambios se aplicarian. Usa --apply.")
else:
    print(f"[APPLY] {total} cambios totales aplicados")