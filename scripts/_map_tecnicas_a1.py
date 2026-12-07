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

tx13 = TX.objects.get(id=13)

print("=== TÉCNICAS A1 con usos libres (usos_total=1 o usos_texto13<2) ===")
print(f"{'num':>3}  {'proc':>4}  {'usos_total':>10}  {'usos_13':>7}  titulo")
print("-" * 100)

for t in TL.objects.filter(nivel_mcer="A1").order_by("numero"):
    usos_total = EJ.objects.filter(tecnica=t).count()
    usos_13 = EJ.objects.filter(tecnica=t, texto=tx13).count()
    # Solo las que pueden recibir una reasignación (no saturadas en el 13)
    if usos_total < 2 and usos_13 < 2:
        titulo = (t.titulo or "")[:60]
        print(f"{t.numero:>3}  {t.proceso:>4}  {usos_total:>10}  {usos_13:>7}  {titulo}")

print()
print("=== TODAS las técnicas A1 (para referencia) ===")
for t in TL.objects.filter(nivel_mcer="A1").order_by("numero"):
    usos_total = EJ.objects.filter(tecnica=t).count()
    usos_13 = EJ.objects.filter(tecnica=t, texto=tx13).count()
    titulo = (t.titulo or "")[:50]
    print(f"  #{t.numero:>3} [{t.proceso}] usos_total={usos_total} usos_13={usos_13}  {titulo}")