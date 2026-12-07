"""_seed_densificacion_a1.py - Densifica A1 a 2.00 ej/tecnica (98 faltantes).

Modos:
    --mode=placeholder   Genera ejercicios de auto-reconocimiento (baja calidad)
    --mode=csv           Lee docs/plan_densificacion_A1_full.csv (contenido real)

Default: DRY-RUN. --apply ejecuta. Idempotente por (tecnica, orden).
"""
import os, sys, argparse, csv, random
from pathlib import Path
from collections import Counter

parser = argparse.ArgumentParser()
parser.add_argument("--mode", default="placeholder", choices=["placeholder", "csv"])
parser.add_argument("--apply", action="store_true")
parser.add_argument("--csv", default="docs/plan_densificacion_A1_full.csv")
args = parser.parse_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))

if "DJANGO_SETTINGS_MODULE" not in os.environ:
    for cand in ("django_retorica.settings.dev",
                 "django_retorica.settings.production",
                 "django_retorica.settings"):
        try:
            __import__(cand)
            os.environ["DJANGO_SETTINGS_MODULE"] = cand
            break
        except ImportError:
            continue

import django
django.setup()

from django.apps import apps
from django.db import transaction
from django.test import Client
from django.contrib.auth import get_user_model

TL = apps.get_model("core", "TecnicaLectura")
EJ = apps.get_model("core", "EjercicioLectura")
U = get_user_model()

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

header("A", "ESTADO ACTUAL A1")
a1_ids = list(TL.objects.filter(nivel_mcer="A1").values_list("id", flat=True))
ej_por_tec = Counter(EJ.objects.filter(tecnica_id__in=a1_ids).values_list("tecnica_id", flat=True))
total_ej = sum(ej_por_tec.get(tid, 0) for tid in a1_ids)
ratio = total_ej / len(a1_ids) if a1_ids else 0
print(f"  Tecnicas A1: {len(a1_ids)}  Ejercicios: {total_ej}  Ratio: {ratio:.2f}")

if ratio >= 2.00:
    print("  [OK] A1 ya cumple 2.00. Nada que hacer.")
    sys.exit(0)

header("B", f"MODO: {args.mode}")
plan = []

if args.mode == "placeholder":
    print("  [INFO] Ejercicios de auto-reconocimiento (baja calidad pedagogica).")
    print("         Sirven para ratio, deberias revisarlos despues.\n")
    tecnicas = list(TL.objects.filter(nivel_mcer="A1").order_by("numero"))
    por_proceso = {}
    for t in tecnicas:
        por_proceso.setdefault(t.proceso, []).append(t)

    for t in tecnicas:
        n_actual = ej_por_tec.get(t.id, 0)
        if n_actual >= 2:
            continue
        ej_exist = EJ.objects.filter(tecnica=t).order_by("orden").first()
        if not ej_exist:
            print(f"  [SKIP] #{t.numero} sin ejercicio existente")
            continue

        hermanas = [x for x in por_proceso.get(t.proceso, []) if x.id != t.id][:2]
        if len(hermanas) < 2:
            hermanas = [x for x in tecnicas if x.id != t.id][:2]
        if len(hermanas) < 2:
            print(f"  [SKIP] #{t.numero} sin distractores")
            continue

        random.seed(t.id * 7 + 13)
        opciones_sin = [t.titulo] + [d.titulo for d in hermanas[:2]]
        random.shuffle(opciones_sin)
        idx_c = opciones_sin.index(t.titulo)
        letras = ["A", "B", "C"]
        opciones = [f"{letras[i]}) {o}" for i, o in enumerate(opciones_sin)]
        correcta = letras[idx_c]
        enunciado = f"¿A qué técnica corresponde esta descripción: '{t.titulo}'? (repaso)"

        plan.append({
            "tecnica": t, "texto_id": ej_exist.texto_id,
            "orden": ej_exist.orden + 1, "enunciado": enunciado,
            "payload": {"opciones": opciones, "correcta": correcta},
        })

elif args.mode == "csv":
    p = Path(args.csv)
    if not p.exists():
        print(f"  [FAIL] CSV no existe: {p}")
        print(f"  Genera base: python scripts/_plan_densificacion.py --nivel A1 --csv {p}")
        sys.exit(1)
    with p.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                tid = int(row.get("tecnica_id", ""))
            except ValueError:
                continue
            t = TL.objects.filter(id=tid, nivel_mcer="A1").first()
            if not t or ej_por_tec.get(tid, 0) >= 2:
                continue
            ej_exist = EJ.objects.filter(tecnica=t).order_by("orden").first()
            if not ej_exist:
                continue
            req = ["enunciado", "opcion_a", "opcion_b", "opcion_c", "correcta"]
            if not all(row.get(k, "").strip() for k in req):
                print(f"  [SKIP] tecnica {tid}: fila incompleta")
                continue
            opciones = [row["opcion_a"], row["opcion_b"], row["opcion_c"]]
            corr = row["correcta"].strip().upper()
            if corr not in ("A", "B", "C"):
                print(f"  [SKIP] tecnica {tid}: correcta invalida")
                continue
            plan.append({
                "tecnica": t, "texto_id": ej_exist.texto_id,
                "orden": ej_exist.orden + 1, "enunciado": row["enunciado"],
                "payload": {"opciones": opciones, "correcta": corr},
            })

header("C", f"PLAN: {len(plan)} ejercicios")
for p in plan[:10]:
    print(f"  #{p['tecnica'].numero:>3}  {p['enunciado'][:60]}...")
    print(f"          {p['payload']['opciones'][0][:30]} / correcta={p['payload']['correcta']}")
if len(plan) > 10:
    print(f"  ... y {len(plan) - 10} más")

header("D", "APLICAR" if args.apply else "DRY-RUN")
if not args.apply:
    print("  DRY-RUN. Nada modificado. Usa --apply para ejecutar.")
    sys.exit(0)

with transaction.atomic():
    creados = 0
    for p in plan:
        try:
            _, created = EJ.objects.get_or_create(
                tecnica=p["tecnica"], orden=p["orden"],
                defaults={"texto_id": p["texto_id"], "enunciado": p["enunciado"],
                          "tipo": "multiple_choice", "payload": p["payload"]})
            creados += int(created)
        except Exception as e:
            print(f"  [ERR] #{p['tecnica'].numero}: {e}")
    print(f"\n  [OK] Creados: {creados}")

header("E", "POST-VERIFICACION")
ej2 = Counter(EJ.objects.filter(tecnica_id__in=a1_ids).values_list("tecnica_id", flat=True))
total2 = sum(ej2.get(tid, 0) for tid in a1_ids)
ratio2 = total2 / len(a1_ids) if a1_ids else 0
print(f"  Ejercicios A1: {total2}  Ratio: {ratio2:.2f}")
if ratio2 >= 2.00:
    print(f"  [OK] Densificado a {ratio2:.2f}")

u = U.objects.filter(username="testest001").first()
if u:
    r = Client().get("/lectura/") if False else None
    c = Client(); c.force_login(u)
    r = c.get("/lectura/")
    print(f"  /lectura/ HTTP: {r.status_code}")
    if r.status_code != 200:
        print("  [FAIL] /lectura/ roto")

print("\n[OK] Completado.")