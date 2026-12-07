import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps

TL = apps.get_model("core", "TecnicaLectura")
EJ = apps.get_model("core", "EjercicioLectura")
TX = apps.get_model("core", "Texto")

tx = TX.objects.get(id=62)  # Lisboa
print(f"Texto id=62: {tx.titulo} ({tx.nivel_mcer})")
print(f"Ejercicios asignados: {EJ.objects.filter(texto=tx).count()}")
print()
for ej in EJ.objects.filter(texto=tx).select_related("tecnica").order_by("id")[:25]:
    print(f"  ej.id={ej.id}  tec=#{ej.tecnica.numero} [{ej.tecnica.nivel_mcer}]  {ej.enunciado[:70]}")
    if ej.payload and "correcta" in ej.payload:
        print(f"    correcta={ej.payload['correcta']}")