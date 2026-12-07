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
tx1 = TX.objects.get(id=1)
print("=== Técnicas A2: usos_total y usos_texto1 ===")
for t in TL.objects.filter(nivel_mcer="A2").order_by("numero"):
    ut = EJ.objects.filter(tecnica=t).count()
    u1 = EJ.objects.filter(tecnica=t, texto=tx1).count()
    print(f"  #{t.numero:>3} [{t.proceso}] ut={ut} u1={u1}  {(t.titulo or '')[:55]}")