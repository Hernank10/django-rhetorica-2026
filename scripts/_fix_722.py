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
p = dict(ej.payload)
p['explicacion'] = 'El texto presenta los relojes como símbolo de la memoria y la tradición: don Elías los paró cuando Emilia se fue, y conservarlos revela que la familia valora la continuidad y la memoria frente al tiempo.'
p['respuesta_esperada'] = 'Que la familia valora la tradición y la memoria: los relojes parados simbolizan la continuidad entre generaciones y el duelo por Emilia.'
p['criterios'] = [
    'Menciona la tradición o la herencia familiar',
    'Relaciona los relojes con la memoria, el duelo o la continuidad',
    'No se limita a describir los relojes sin interpretar'
]
ej.enunciado = '¿Qué se puede inferir sobre don Elías y su familia a partir de cómo conserva los relojes en La casa de los relojes?'
ej.payload = p
ej.save()
print('OK 722 actualizado')
print('   enunciado:', ej.enunciado)
print('   payload keys:', list(ej.payload.keys()))