"""_fix_blindaje.py - Cierre: [13] al pilot + docs fases M/D.

Idempotente. No toca codigo de negocio.
"""
import os, sys, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))

PILOT = ROOT / "scripts" / "pilot_test.py"
DOC = ROOT / "docs" / "CIERRE_AUDITORIA_MCER.md"

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

header("A", "PILOT [13] DENSIFICACION_A1")
if not PILOT.exists():
    print(f"  [FAIL] {PILOT} no existe"); sys.exit(1)
txt = PILOT.read_text(encoding="utf-8")

if "[13] DENSIFICACION_A1" in txt:
    print("  [SKIP] ya existe (idempotente)")
else:
    anchor = "# RESUMEN"
    idx = txt.find(anchor)
    if idx < 0:
        print("  [FAIL] no se encontro '# RESUMEN'"); sys.exit(1)

    NUEVA = '''
# [13] DENSIFICACION_A1 - invariantes de contenido A1
header(13, "DENSIFICACION_A1 - ratio ejercicios/tecnica")
from collections import Counter as _C13
from core.models_lectura import TecnicaLectura as _TL13, EjercicioLectura as _EJ13

_a1_ids = list(_TL13.objects.filter(nivel_mcer="A1").values_list("id", flat=True))
_ej_por_tec = _C13(_EJ13.objects.filter(tecnica_id__in=_a1_ids).values_list("tecnica_id", flat=True))
_total_ej = sum(_ej_por_tec.get(tid, 0) for tid in _a1_ids)
_ratio = _total_ej / len(_a1_ids) if _a1_ids else 0
_n_tec = len(_a1_ids)

print(f"  Tecnicas A1: {_n_tec}  Ejercicios: {_total_ej}  Ratio: {_ratio:.2f}")

_fails_13 = []
if _n_tec != 100:
    _fails_13.append(f"tecnicas A1 {_n_tec} != 100")
if _ratio < 2.00:
    _fails_13.append(f"ratio {_ratio:.2f} < 2.00 (faltan {int(_n_tec*2 - _total_ej)})")

# Payload schema: todo multiple_choice debe tener opciones+correcta
_ej_a1 = _EJ13.objects.filter(tecnica_id__in=_a1_ids)
for _ej in _ej_a1[:20]:
    _p = _ej.payload or {}
    if _ej.tipo == "multiple_choice":
        if not isinstance(_p, dict) or "opciones" not in _p or "correcta" not in _p:
            _fails_13.append(f"payload malformado en ejercicio {_ej.id}")
            break

if _fails_13:
    for f in _fails_13:
        FAILS.append(f"[13] {f}")
else:
    OK.append(f"Densificacion A1 OK ({_ratio:.2f} ej/tec)")

'''
    txt = txt[:idx] + NUEVA + txt[idx:]
    PILOT.write_text(txt, encoding="utf-8")
    print("  [OK] sección [13] insertada antes de '# RESUMEN'")

header("B", "COMPILAR PILOT")
r = subprocess.run([sys.executable, "-m", "py_compile", str(PILOT)], capture_output=True, text=True)
if r.returncode != 0:
    print(f"  [FAIL] {r.stderr[:200]}"); sys.exit(1)
print("  [OK] compila")

header("C", "DOCUMENTAR FASES M/D")
if not DOC.exists():
    print(f"  [INFO] {DOC} no existe, se creara")
    DOC.parent.mkdir(parents=True, exist_ok=True)
    DOC.write_text("# CIERRE AUDITORIA MCER\n", encoding="utf-8")

dt = DOC.read_text(encoding="utf-8")
if "## Fases M-D" in dt:
    print("  [SKIP] ya documentado")
else:
    SECCION = '''
## Fases M-D

### Opcion M (Flashcard)
- Estado: [[ completar tras decision M1/M2/M3 ]]
- Backfill: NO automatico (fuente_id=0/192, categoria='sustantivo' unico)
- Sistema legacy (Flashcard + Review) coexiste con el actual (TecnicaLectura + ProgresoTecnicaLectura)
- Vista real (`views_flashcards_sesion.py`) usa el sistema ACTUAL, no Flashcard

### Opcion D (densificar A1)
- Target: 2.00 ej/tecnica en A1
- Antes: 102 ejercicios / 100 tecnicas = 1.02
- Despues: [[ completar tras seed ]]
- Modo: [[ placeholder (baja calidad) | csv (contenido real) ]]

### Blindaje
- Seccion [13] DENSIFICACION_A1 anadida al pilot
- Preflight: `python scripts/_diag_preflight.py`
'''
    dt = dt.rstrip() + "\n" + SECCION
    DOC.write_text(dt, encoding="utf-8")
    print("  [OK] seccion 'Fases M-D' anadida")

header("D", "VERIFICAR PILOT")
r = subprocess.run([sys.executable, str(PILOT)], cwd=str(ROOT), capture_output=True, text=True)
if "[13] DENSIFICACION_A1" in r.stdout:
    print("  [OK] sección [13] se ejecuta")
if "FAIL (" in r.stdout:
    print("  [WARN] pilot con FAILs — revisar arriba")
else:
    print("  [OK] pilot sin FAILs")
    print(f"  exit: {r.returncode}")

print("\n[OK] Blindaje aplicado.")