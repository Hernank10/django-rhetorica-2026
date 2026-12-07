import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")
TX = apps.get_model("core", "Texto")

tx = TX.objects.get(id=32)
ejs = list(EJ.objects.filter(texto=tx).select_related("tecnica").order_by("id"))
print(f"Texto 32: {tx.titulo} ({tx.nivel_mcer}) - {len(ejs)} ejercicios")
print()
for ej in ejs:
    p = ej.payload if isinstance(ej.payload, dict) else {}
    ops = p.get("opciones", []) or []
    corr = p.get("correcta")
    enunciado = (ej.enunciado or "").replace("\n", " ")
    print(f"ej.id={ej.id}  tec=#{ej.tecnica.numero if ej.tecnica else '?'}  correcta={corr}")
    print(f"   Q: {enunciado[:110]}")
    for i, op in enumerate(ops):
        letra = "ABCD"[i] if i < 4 else "?"
        print(f"      {letra}) {str(op)[:90]}")
    print()