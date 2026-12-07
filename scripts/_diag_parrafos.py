import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
TX = apps.get_model("core", "Texto")
EJ = apps.get_model("core", "EjercicioLectura")

print(f"{'id':>4}  {'nivel':>5}  {'parr':>4}  {'pals':>5}  {'ejs':>4}  {'laxa':>6}  titulo")
print("-" * 90)
total_1p = 0
for tx in TX.objects.all().order_by("nivel_mcer", "id"):
    cuerpo = tx.cuerpo or ""
    parrafos = len([p for p in cuerpo.split(chr(10)+chr(10)) if p.strip()])
    palabras = len(cuerpo.split())
    ejs = list(EJ.objects.filter(texto=tx))
    n = len(ejs) or 1
    # laxa rápida: 2+ tokens comunes con el cuerpo
    import re
    body_tokens = set(re.findall(r"\b[a-záéíóúñü]{5,}\b", cuerpo.lower()))
    ok = 0
    for ej in ejs:
        p = ej.payload if isinstance(ej.payload, dict) else {}
        txt = (ej.enunciado or "") + " " + " ".join(str(o) for o in p.get("opciones", []))
        t = set(re.findall(r"\b[a-záéíóúñü]{5,}\b", txt.lower()))
        if len(t & body_tokens) >= 2:
            ok += 1
    pct = 100.0 * ok / n
    flag = ""
    if parrafos == 1:
        flag = "  <-- 1 PARRAFO"
        total_1p += 1
    print(f"{tx.id:>4}  {tx.nivel_mcer:>5}  {parrafos:>4}  {palabras:>5}  {len(ejs):>4}  {pct:>5.1f}%  {tx.titulo[:40]}{flag}")
print()
print(f"Textos con 1 parrafo: {total_1p}")