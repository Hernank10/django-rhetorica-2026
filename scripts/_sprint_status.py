import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
SCRIPTS = ROOT / "scripts"

import argparse
parser = argparse.ArgumentParser()
parser.add_argument("--texto", type=int, required=True)
args = parser.parse_args()
ID = args.texto

print(f"\n{'='*70}")
print(f"  ESTADO DEL SPRINT - Texto {ID}")
print(f"{'='*70}")

scripts = [
    f"_check_{ID}.py",
    f"_verify_dest_{ID}.py",
    f"_update_body_{ID}.py",
    f"_dedup_{ID}.py",
    f"_reassign_{ID}.py",
    f"_fix_meta_{ID}.py",
    f"_create_{ID}.py",
    f"_renumber_{ID}.py",
]
for s in scripts:
    path = SCRIPTS / s
    status = "OK" if path.exists() else "FALTA"
    print(f"  [{status:>5}] {s}")