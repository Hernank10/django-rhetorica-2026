import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
TL = apps.get_model("core", "TecnicaLectura")

print("=== Campos del modelo TecnicaLectura ===")
for f in TL._meta.get_fields():
    print(f"  {f.name}  ({type(f).__name__})  null={getattr(f,'null','?')}  blank={getattr(f,'blank','?')}")
print()
print("=== Primeros 3 registros A1 (para ver qué texto hay) ===")
for t in TL.objects.filter(nivel_mcer="A1").order_by("numero")[:3]:
    d = {f.name: getattr(t, f.name, None) for f in TL._meta.get_fields() if hasattr(t, f.name)}
    print(f"  #{t.numero}: {d}")