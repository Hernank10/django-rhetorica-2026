"""_plan_densificacion.py - Dry-run del plan para densificar ejercicios.

Modo read-only. NO escribe. Genera un CSV con el plan.

Uso:
    python scripts/_plan_densificacion.py --nivel B1
    python scripts/_plan_densificacion.py --nivel A1 --target 2 --csv plan_A1.csv
"""
import os, sys, argparse, csv
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--nivel", default="B1", choices=["A1","A2","B1","B2","C1","C2"])
parser.add_argument("--target", type=int, default=2, help="Ejercicios objetivo por tecnica")
parser.add_argument("--csv", default=None, help="Exportar plan a CSV")
args, _ = parser.parse_known_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
if "DJANGO_SETTINGS_MODULE" not in os.environ:
    os.environ["DJANGO_SETTINGS_MODULE"] = "django_retorica.settings.dev"
import django
django.setup()

from django.apps import apps
from collections import Counter

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

TL = apps.get_model("core", "TecnicaLectura")
EJ = apps.get_model("core", "EjercicioLectura")

header("A", f"Plan de densificacion: nivel {args.nivel}, target {args.target} ej/tecnica")

b1_ids = list(TL.objects.filter(nivel_mcer=args.nivel).values_list("id", flat=True))
print(f"  Tecnicas {args.nivel}: {len(b1_ids)}")

ej_por_tec = Counter(EJ.objects.filter(tecnica_id__in=b1_ids).values_list("tecnica_id", flat=True))
tecnicas = list(TL.objects.filter(id__in=b1_ids).order_by("numero"))

plan = []
for t in tecnicas:
    n_actual = ej_por_tec.get(t.id, 0)
    faltan = max(0, args.target - n_actual)
    if faltan > 0:
        plan.append({
            "tecnica_id": t.id,
            "numero": t.numero,
            "proceso": t.proceso,
            "titulo": t.titulo[:60],
            "ejercicios_actuales": n_actual,
            "faltan": faltan,
            "tipos_sugeridos": "multiple_choice,ordering" if n_actual == 1 else "multiple_choice,ordering,fill_blank",
        })

header("B", "Resumen del plan")
print(f"  Tecnicas a densificar: {len(plan)}")
print(f"  Ejercicios a crear:    {sum(p['faltan'] for p in plan)}")

by_proceso = Counter(p["proceso"] for p in plan)
print(f"\n  Distribucion por proceso:")
for proc, n in by_proceso.most_common():
    print(f"    {proc[:40]:<40} {n}")

header("C", "Primeras 10 tecnicas del plan")
for p in plan[:10]:
    print(f"  #{p['numero']:>3}  [{p['proceso'][:18]:<18}]  +{p['faltan']} ej  {p['titulo'][:40]}")

if args.csv:
    path = Path(args.csv)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(plan[0].keys()) if plan else [])
        w.writeheader()
        for p in plan:
            w.writerow(p)
    print(f"\n  [OK] Plan exportado a {path} ({len(plan)} filas)")

header("D", "PROXIMO PASO")
print("  Este script es DRY-RUN. No ha escrito nada.")
print("  Cuando decidas crear los ejercicios:")
print("    python scripts/_plan_densificacion.py --nivel A1 --csv docs/plan_A1.csv")
print("    # revisar el CSV, escribir los ejercicios, luego seed con:")
print("    python scripts/_seed_ejercicios_nuevos.py --nivel A1 --apply")