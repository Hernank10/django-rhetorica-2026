import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")

for ej_id in [2041, 2042, 2043, 2044]:
    ej = EJ.objects.get(id=ej_id)
    p = ej.payload if isinstance(ej.payload, dict) else {}
    ops = p.get("opciones", [])
    print(f"ej.id={ej_id}  n_ops={len(ops)}  correcta={p.get('correcta')}")
    for i, op in enumerate(ops):
        letra = "ABCD"[i] if i < 4 else "?"
        print(f"   {letra}) {op[:70]}")
    print()