import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps

EJ = apps.get_model("core", "EjercicioLectura")
TX = apps.get_model("core", "Texto")
tx = TX.objects.get(id=29)
ejs = list(EJ.objects.filter(texto=tx).select_related("tecnica").order_by("id"))
print(f"Texto {tx.id}: {tx.titulo} ({tx.nivel_mcer}) - {len(ejs)} ejercicios")
print()
mal_ordenados = 0
for ej in ejs[:15]:
    payload = ej.payload if isinstance(ej.payload, dict) else {}
    ops = payload.get("opciones", [])
    correcta = payload.get("correcta")
    print(f"ej.id={ej.id}  tec=#{ej.tecnica.numero if ej.tecnica else '?'}  correcta={correcta}")
    for i, op in enumerate(ops):
        print(f"   [{i}] {op}")
    # Detectar si las opciones están etiquetadas y en orden distinto al índice
    etiquetas = []
    for op in ops:
        s = str(op).strip()
        if s[:2] in ("A)", "B)", "C)", "D)"):
            etiquetas.append(s[0])
        else:
            etiquetas.append("?")
    if etiquetas != ["A","B","C","D"][:len(etiquetas)]:
        print(f"   >>> DESORDENADA: etiquetas={etiquetas}")
        mal_ordenados += 1
    print()
print(f"Total mal ordenados (en los primeros 15): {mal_ordenados}")