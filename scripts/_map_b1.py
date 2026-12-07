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
print("=== Técnicas B1 con usos ===")
for t in TL.objects.filter(nivel_mcer="B1").order_by("numero"):
    ut = EJ.objects.filter(tecnica=t).count()
    u24 = EJ.objects.filter(tecnica=t, texto_id=24).count()
    print(f"  #{t.numero:>3} [{t.proceso}] ut={ut} u24={u24}  {t.titulo[:55]}")