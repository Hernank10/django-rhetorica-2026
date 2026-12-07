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
for ej_id in [1742, 112, 722]:
    try:
        ej = EJ.objects.get(id=ej_id)
    except EJ.DoesNotExist:
        print(f"ej.id={ej_id} NO EXISTE")
        continue
    p = ej.payload if isinstance(ej.payload, dict) else {}
    ops = p.get("opciones", []) or []
    corr = p.get("correcta")
    tx = TX.objects.get(id=ej.texto_id)
    print(f"ej.id={ej_id}  texto={ej.texto_id} [{tx.nivel_mcer}] «{tx.titulo}»")
    print(f"   tec=#{ej.tecnica.numero if ej.tecnica else '?'}  correcta='{corr}'  n_ops={len(ops)}")
    print(f"   payload keys: {list(p.keys())}")
    print(f"   Q: {(ej.enunciado or '')[:120]}")
    for i, op in enumerate(ops):
        letra = "ABCD"[i] if i < 4 else "?"
        print(f"      {letra}) {str(op)[:90]}")
    print()