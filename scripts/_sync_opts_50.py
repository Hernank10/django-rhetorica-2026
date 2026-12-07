import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")

# Ver si el modelo tiene campo 'opciones' o 'correcta' a nivel de columna
fields = [f.name for f in EJ._meta.get_fields() if hasattr(EJ, f.name)]
print("Campos del modelo EjercicioLectura:", fields)
print()

# Si tiene 'opciones' o 'correcta' como campo, sincronizarlos desde payload
for ej_id in [2041, 2042, 2043, 2044]:
    ej = EJ.objects.get(id=ej_id)
    p = ej.payload if isinstance(ej.payload, dict) else {}
    if hasattr(ej, "opciones"):
        ej.opciones = p.get("opciones", [])
        print(f"sync ej.id={ej_id}  opciones={ej.opciones}")
    if hasattr(ej, "correcta"):
        ej.correcta = p.get("correcta", "")
        print(f"sync ej.id={ej_id}  correcta={ej.correcta}")
    ej.save()
print("OK: sincronizacion payload -> campo")