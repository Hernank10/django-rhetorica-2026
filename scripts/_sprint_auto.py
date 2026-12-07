import os, sys, subprocess, json, argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
PY = sys.executable  # Python portable
SCRIPTS = ROOT / "scripts"

parser = argparse.ArgumentParser()
parser.add_argument("--texto", type=int, required=True)
parser.add_argument("--apply", action="store_true", help="Aplicar cambios (sin esto, dry-run)")
parser.add_argument("--skip-body", action="store_true", help="Saltar _update_body (si ya se hizo)")
parser.add_argument("--skip-dedup", action="store_true", help="Saltar _dedup")
parser.add_argument("--skip-reassign", action="store_true", help="Saltar _reassign")
parser.add_argument("--skip-fix-meta", action="store_true", help="Saltar _fix_meta")
parser.add_argument("--skip-create", action="store_true", help="Saltar _create")
args = parser.parse_args()

ID = args.texto
APPLY = args.apply

def run(script_name, extra_args=None, required=True):
    """Ejecuta un script si existe. Si no existe y required=False, lo salta."""
    path = SCRIPTS / script_name
    if not path.exists():
        if required:
            print(f"\n[FALTA] {script_name} no existe. Crearlo antes de continuar.")
            return False
        else:
            print(f"\n[SKIP] {script_name} no existe (opcional)")
            return True
    cmd = [PY, str(path)] + (extra_args or [])
    print(f"\n{'='*70}")
    print(f"  EJECUTANDO: {' '.join(cmd)}")
    print(f"{'='*70}")
    r = subprocess.run(cmd, cwd=str(ROOT))
    return r.returncode == 0

def run_auditoria():
    """Ejecuta la auditoría y devuelve el estado."""
    cmd = [PY, str(SCRIPTS / "_auditoria_full.py"), "--texto", str(ID), "--verbose"]
    print(f"\n{'='*70}")
    print(f"  AUDITORIA: {' '.join(cmd)}")
    print(f"{'='*70}")
    r = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    print(r.stdout)
    return r.stdout

def run_pilot():
    """Ejecuta el pilot test."""
    cmd = [PY, str(SCRIPTS / "pilot_test.py")]
    print(f"\n{'='*70}")
    print(f"  PILOT TEST")
    print(f"{'='*70}")
    r = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    # Solo mostrar el resumen final
    lines = r.stdout.splitlines()
    for line in lines:
        if "RESUMEN" in line or "OK (" in line or "PILOT TEST OK" in line or "B1:" in line or "MIXTO" in line or "MAL" in line:
            print(line)
    return r.stdout

print(f"\n{'#'*70}")
print(f"  SPRINT AUTO - Texto {ID}")
print(f"  Modo: {'APPLY' if APPLY else 'DRY-RUN'}")
print(f"{'#'*70}")

# 1. Baseline
if not run(f"_check_{ID}.py"):
    print(f"\n[STOP] _check_{ID}.py falló. Revisar antes de continuar.")
    sys.exit(1)

# 2. Verificar destinos (solo si existe)
if not run(f"_verify_dest_{ID}.py", required=False):
    print(f"\n[WARN] _verify_dest_{ID}.py falló. Revisar duplicados antes de reassign.")

# 3. Cuerpo
if not args.skip_body:
    if not run(f"_update_body_{ID}.py", ["--apply"] if APPLY else []):
        print(f"\n[STOP] _update_body_{ID}.py falló.")
        sys.exit(1)

# 4. Dedup
if not args.skip_dedup:
    if not run(f"_dedup_{ID}.py", required=False):
        print(f"\n[WARN] _dedup_{ID}.py falló o no existe.")

# 5. Reassign
if not args.skip_reassign:
    if not run(f"_reassign_{ID}.py", required=False):
        print(f"\n[WARN] _reassign_{ID}.py falló o no existe.")

# 6. Fix meta
if not args.skip_fix_meta:
    if not run(f"_fix_meta_{ID}.py", required=False):
        print(f"\n[WARN] _fix_meta_{ID}.py falló o no existe.")

# 7. Create
if not args.skip_create:
    if not run(f"_create_{ID}.py", required=False):
        print(f"\n[WARN] _create_{ID}.py falló o no existe.")

# 8. Renumber
if not run(f"_renumber_{ID}.py"):
    print(f"\n[STOP] _renumber_{ID}.py falló.")
    sys.exit(1)

# 9. Auditoría
auditoria_out = run_auditoria()

# 10. Pilot test
pilot_out = run_pilot()

# 11. Resumen
print(f"\n{'#'*70}")
print(f"  RESUMEN FINAL - Texto {ID}")
print(f"{'#'*70}")
print(f"  Modo: {'APPLY' if APPLY else 'DRY-RUN (nada se ha aplicado)'}")
print(f"  Auditoría: revisar la salida de arriba")
print(f"  Pilot: revisar la salida de arriba")
print(f"\n  Si todo OK, crear el JSON y commitear:")
print(f"    python -c \"import json; data={{'texto_id':{ID},...}}; json.dump(...)\"")
print(f"    git add -f docs/audit_{ID}_final.json scripts/_check_{ID}.py ...")
print(f"    git commit -m 'fix(mcer): cerrar texto {ID} - ...'")
print(f"    git push origin main")