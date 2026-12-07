import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
TX = apps.get_model("core", "Texto")

nuevo_cuerpo = """Cómo hacer una tortilla

Para hacer una tortilla de patatas necesitas cuatro huevos, dos patatas, aceite y sal. Estos son los ingredientes básicos de la receta, y con ellos se puede hacer una tortilla paso a paso.

Primero, pela las patatas y córtalas en trozos pequeños. Después, fríelas en aceite durante diez minutos, hasta que estén doradas.

Mientras se fríen las patatas, bate los huevos en un bol. Luego, mezcla las patatas con los huevos batidos.

Finalmente, pon la mezcla en la sartén y cocina la tortilla cinco minutos por cada lado. La tortilla está lista cuando es dorada por fuera y jugosa por dentro."""

tx = TX.objects.get(id=50)
print("ANTES:")
print(tx.cuerpo)
print()
print(f"Longitud: {len(tx.cuerpo)} chars")
print(f"Párrafos: {len([p for p in tx.cuerpo.split(chr(10)+chr(10)) if p.strip()])}")
print()
print("NUEVO:")
print(nuevo_cuerpo)
print()
print(f"Longitud: {len(nuevo_cuerpo)} chars")
print(f"Párrafos: {len([p for p in nuevo_cuerpo.split(chr(10)+chr(10)) if p.strip()])}")

if "--apply" in sys.argv:
    tx.cuerpo = nuevo_cuerpo
    tx.save(update_fields=["cuerpo"])
    print("\n[OK] Texto 50 actualizado en BD (4 párrafos)")
else:
    print("\n[DRY-RUN] Para aplicar: --apply")