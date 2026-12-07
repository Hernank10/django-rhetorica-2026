import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")
ej = EJ.objects.get(id=722)
print('texto_id:', ej.texto_id)
print('enunciado:', ej.enunciado)
print('payload keys:', list(ej.payload.keys()))
print('respuesta_esperada:', ej.payload.get('respuesta_esperada', '')[:100])
print('criterios:', ej.payload.get('criterios', []))