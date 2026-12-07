"""_fix_mis_cursos.py - Fix ortografia/redaccion en /estudiante/cursos/ (bytes-safe)"""
import sys
from pathlib import Path

APPLY = "--apply" in sys.argv
cwd = Path.cwd()
TPL = cwd / "core" / "templates" / "core" / "estudiante" / "mis_cursos.html"

if not TPL.exists():
    print(f"[FAIL] No existe {TPL}"); sys.exit(1)

raw = TPL.read_bytes()
txt = raw.decode("utf-8")
has_crlf = b"\r\n" in raw
print(f"[INFO] {TPL.relative_to(cwd)}  ({len(raw)} bytes, {'CRLF' if has_crlf else 'LF'})")

FIXES = [
    ("RUTA-01", "Cada curso esta formado", "Cada curso está formado"),
    ("RUTA-02", "3 o 4 modulos",          "3 o 4 módulos"),
    ("RUTA-03", "cada modulo contiene",   "cada módulo contiene"),
    ("RUTA-04", "Curso → Modulos → Lecciones", "Curso → Módulos → Lecciones"),
    ("RUTA-05", "dice cuantas lecciones", "dice cuántas lecciones"),
    ("RUTA-06", "DURACION",               "DURACIÓN"),
    ("RUTA-07", "(3 modulos) o 180h (4 modulos)", "(3 módulos) o 180h (4 módulos)"),
    ("RUTA-08", "Estimacion, no obligacion.", "Estimación, no obligación."),
    ("RUTA-09", "Introduccion",           "Introducción"),
    ("RUTA-10", "Consolidacion",          "Consolidación"),
    ("RUTA-11", "Especializacion",        "Especialización"),
    ("RUTA-12", "Por donde empezar:",     "Por dónde empezar:"),
    ("RUTA-13", "cursos estan al 0/12",   "cursos están al 0/12"),
    ("RUTA-14", "(Comprension Lectora,",  "(Comprensión Lectora,"),
    # Si el diag confirma que Basico esta en template hardcodeado:
    ("BADGE-01", ">Basico<", ">Básico<"),
]

print(f"FIX mis_cursos.html  [{'APPLY' if APPLY else 'DRY-RUN'}]")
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
    print(f"[APPLY] {aplicados} cambios. File size: {TPL.stat().st_size} bytes")
    if has_crlf and b"\r\n" not in txt.encode("utf-8"):
        print("[WARN] CRLF se perdio!")
    else:
        print(f"[OK] Line endings preservados ({'CRLF' if has_crlf else 'LF'})")