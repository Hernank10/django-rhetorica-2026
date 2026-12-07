import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")

for ej_id in [879, 1402, 1407, 1429]:
    try:
        ej = EJ.objects.get(id=ej_id)
    except EJ.DoesNotExist:
        print(f"ej.id={ej_id} NO EXISTE")
        continue
    p = ej.payload if isinstance(ej.payload, dict) else {}
    print(f"ej.id={ej.id}  texto={ej.texto_id}  tec=#{ej.tecnica.numero if ej.tecnica else '?'}  orden={ej.orden!r}")
    print(f"   enunciado: {(ej.enunciado or '')[:80]}")
    print(f"   payload keys: {list(p.keys())}")
    print(f"   opciones: {p.get('opciones', 'NO EXISTE')}")
    print(f"   correcta: {p.get('correcta', 'NO EXISTE')}")
    print(f"   explicacion: {(p.get('explicacion') or '')[:80]}")
    print()