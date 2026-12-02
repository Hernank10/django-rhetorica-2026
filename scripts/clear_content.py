# scripts/clear_content.py
# Borra solo modelos de contenido (no user-dependent) para recargar fixtures.
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps

# Orden inverso a FKs
CONTENT_MODELS = [
    "Recurso", "ContenidoJSON", "Flashcard",
    "PreguntaEvaluacion", "EvaluacionCurso",
    "Leccion", "Modulo", "Curso",
    "EjercicioTecnica", "EjercicioGramatical", "EjercicioLinguistico",
    "Logro", "Certificacion",
]

for name in CONTENT_MODELS:
    try:
        m = apps.get_model("core", name)
        c = m.objects.count()
        if c:
            m.objects.all().delete()
            print(f"[OK] Borrados {c} {name}")
    except LookupError:
        print(f"[WARN] Modelo {name} no existe")