"""_fix_mis_cursos_v2.py - Residuales escondidos: multi-linea, entidades &rarr;, tags <strong>"""
import sys, re
from pathlib import Path

APPLY = "--apply" in sys.argv
TPL = Path("core/templates/core/estudiante/mis_cursos.html")

if not TPL.exists():
    print(f"[FAIL] No existe {TPL}"); sys.exit(1)

raw = TPL.read_bytes()
txt = raw.decode("utf-8")
has_crlf = b"\r\n" in raw
print(f"[INFO] {TPL.relative_to(TPL.parent.parent.parent.parent)}  ({len(raw)} bytes, {'CRLF' if has_crlf else 'LF'})")
print(f"FIX mis_cursos_v2  [{'APPLY' if APPLY else 'DRY-RUN'}]")
print("=" * 78)

aplicados = 0

# RUTA-03: multi-linea con \r\n y espacios
txt, n = re.subn(r"cada modulo(\s+)contiene", r"cada módulo\1contiene", txt)
print(f"  [RUTA-03] {n}x  (regex multi-linea)")
aplicados += n

# RUTA-04: entidad &rarr; (NO el caracter →)
n = txt.count("Curso &rarr; Modulos &rarr;")
if n:
    txt = txt.replace("Curso &rarr; Modulos &rarr;", "Curso &rarr; Módulos &rarr;")
    print(f"  [RUTA-04] {n}x  (entidad &rarr;)")
    aplicados += n
else:
    print(f"  [RUTA-04] 0x  (entidad &rarr;)")

# RUTA-07: (3 modulos) con <strong> entre medio
n = txt.count("(3 modulos) o <strong>180h</strong> (4 modulos)")
if n:
    txt = txt.replace(
        "(3 modulos) o <strong>180h</strong> (4 modulos)",
        "(3 módulos) o <strong>180h</strong> (4 módulos)")
    print(f"  [RUTA-07] {n}x  (<strong> entre medio)")
    aplicados += n
else:
    print(f"  [RUTA-07] 0x  (<strong> entre medio)")

# RUTA-13: estan al <strong>0/12</strong>
n = txt.count("cursos estan al <strong>0/12</strong>")
if n:
    txt = txt.replace(
        "cursos estan al <strong>0/12</strong>",
        "cursos están al <strong>0/12</strong>")
    print(f"  [RUTA-13] {n}x  (<strong> entre medio)")
    aplicados += n
else:
    print(f"  [RUTA-13] 0x  (<strong> entre medio)")

# RUTA-06: NO esta en template. No se toca. Investigacion aparte.

print()
if aplicados == 0:
    print("[WARN] Nada aplicado")
elif not APPLY:
    print(f"[DRY-RUN] {aplicados} cambios. Usa --apply.")
else:
    TPL.write_bytes(txt.encode("utf-8"))
    print(f"[APPLY] {aplicados} cambios. File size: {TPL.stat().st_size} bytes")
    if has_crlf and b"\r\n" in txt.encode("utf-8"):
        print("[OK] CRLF preservado")
    else:
        print("[WARN] CRLF se perdio!")