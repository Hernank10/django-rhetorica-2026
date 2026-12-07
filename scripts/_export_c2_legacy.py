import pathlib
import os, sys, re

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps

TX = apps.get_model("core", "Texto")

def wc(text):
    text = re.sub(r"<[^>]+>", " ", str(text or ""))
    return len(re.findall(r"\b[\wáéíóúñÁÉÍÓÚÑü]+\b", text))

out = pathlib.Path("scripts/_c2_legacy_export.txt")
with out.open("w", encoding="utf-8") as f:
    for tx_id in (33, 34, 35):
        tx = TX.objects.get(id=tx_id)
        w = wc(tx.cuerpo)
        f.write("=" * 78 + "\n")
        f.write(f"[id={tx.id}] {tx.titulo}\n")
        f.write(f"palabras={w}  tipo={tx.tipo}\n")
        f.write("-" * 78 + "\n")
        f.write(tx.cuerpo + "\n\n")

print(f"[OK] Exportado a {out}")
print(f"[OK] Longitud: {out.stat().st_size} bytes")