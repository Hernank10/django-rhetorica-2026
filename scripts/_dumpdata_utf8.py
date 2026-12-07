# scripts/_dumpdata_utf8.py
import os, sys, io
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")

import django
django.setup()
from django.core.management import call_command

output_path = ROOT / "fixtures" / "current_state.json"
output_path.parent.mkdir(exist_ok=True)

with open(output_path, "w", encoding="utf-8") as f:
    call_command(
        "dumpdata",
        "--natural-foreign",
        "--natural-primary",
        "-e", "contenttypes",
        "-e", "auth.Permission",
        "-e", "admin.logentry",
        "-e", "sessions.session",
        "--indent", "2",
        stdout=f,
    )

print(f"[OK] Exportado a {output_path}")
print(f"[OK] Tamaño: {output_path.stat().st_size / 1024 / 1024:.2f} MB")