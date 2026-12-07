"""_export_a2_textos.py - Vuelca los 10 textos A2 con tecnicas asignadas."""
import os, sys, re
from pathlib import Path
from collections import defaultdict

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
if "DJANGO_SETTINGS_MODULE" not in os.environ:
    os.environ["DJANGO_SETTINGS_MODULE"] = "django_retorica.settings.dev"
import django; django.setup()
from django.apps import apps

TL = apps.get_model("core", "TecnicaLectura")
EJ = apps.get_model("core", "EjercicioLectura")
TX = apps.get_model("core", "Texto")

def wc(text):
    text = re.sub(r"<[^>]+>", " ", str(text or ""))
    return len(re.findall(r"\b[\wáéíóúñÁÉÍÓÚÑü]+\b", text))

textos = list(TX.objects.filter(nivel_mcer="A2").order_by("id"))
print(f"=== 10 TEXTOS A2 ===\n")

# Mapeo tecnica -> texto (actual post-F2)
tec_por_texto = defaultdict(list)
for ej in EJ.objects.filter(tecnica__nivel_mcer="A2").values("tecnica_id", "texto_id"):
    if ej["tecnica_id"] and ej["texto_id"]:
        tec_por_texto[ej["texto_id"]].append(ej["tecnica_id"])

for tx in textos:
    tec_ids = sorted(set(tec_por_texto.get(tx.id, [])))
    tec_nums = list(TL.objects.filter(id__in=tec_ids).order_by("numero").values_list("numero", flat=True))

    print("="*78)
    print(f"[id={tx.id}] {tx.titulo}")
    print(f"tipo={tx.tipo}  palabras={wc(tx.cuerpo)}  tecnicas_asignadas={len(tec_nums)}")
    print(f"tecnicas: {tec_nums}")
    print("-"*78)
    print(tx.cuerpo)
    print()

# Tecnicas sin texto asignado
todas_tec = set(TL.objects.filter(nivel_mcer="A2").values_list("id", flat=True))
asignadas = set(tid for lst in tec_por_texto.values() for tid in lst)
sin_texto = todas_tec - asignadas
if sin_texto:
    nums = list(TL.objects.filter(id__in=sin_texto).order_by("numero").values_list("numero", flat=True))
    print(f"\n[WARN] {len(sin_texto)} tecnicas sin texto: {nums}")
else:
    print(f"\n[OK] Todas las 100 tecnicas estan asignadas a un texto")