"""_diag_opcion_d.py - Diagnostico para Opcion D (densificar A1 a 2.00 ej/tec)."""
import os, sys, argparse, csv
from pathlib import Path
from collections import Counter

parser = argparse.ArgumentParser()
parser.add_argument("--log", default=None)
parser.add_argument("--csv", default=None)
args, _ = parser.parse_known_args()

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
from django.conf import settings

OK, WARN, FAILS, INFO = [], [], [], []

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

def safe_get(name):
    try:
        return apps.get_model("core", name)
    except LookupError:
        return None

header("A", "SETTINGS")
print(f"  SETTINGS_MODULE: {os.environ.get('DJANGO_SETTINGS_MODULE')}")
print(f"  USE_TZ:          {settings.USE_TZ}")

TL = safe_get("TecnicaLectura")
EJ = safe_get("EjercicioLectura")
TX = safe_get("Texto")
if not TL or not EJ:
    print("  [FAIL] modelos MCER no disponibles"); sys.exit(1)

header("B", "ESTADO ACTUAL DE A1")
a1_ids = list(TL.objects.filter(nivel_mcer="A1").values_list("id", flat=True))
ej_por_tec = Counter(EJ.objects.filter(tecnica_id__in=a1_ids).values_list("tecnica_id", flat=True))
counts = [ej_por_tec.get(tid, 0) for tid in a1_ids]
total_ej = sum(counts)
ratio = total_ej / len(a1_ids) if a1_ids else 0
faltan = sum(1 for c in counts if c < 2)

print(f"  Tecnicas A1:    {len(a1_ids)}")
print(f"  Ejercicios A1:  {total_ej}")
print(f"  Ratio actual:   {ratio:.2f}")
print(f"  Faltan para 2:  {len(a1_ids)*2 - total_ej}")

if ratio >= 2.00:
    OK.append(f"A1 ya en {ratio:.2f}"); print(f"\n  [OK] A1 ya cumple"); sys.exit(0)

dist = Counter(counts)
print(f"\n  Distribucion (ejercicios/tecnica):")
for k in sorted(dist.keys()):
    print(f"    {k}: {dist[k]} tecnicas")

header("C", "TIPOS DE EJERCICIO EN A1")
tipos = Counter(EJ.objects.filter(tecnica_id__in=a1_ids).values_list("tipo", flat=True))
for tipo, n in tipos.most_common():
    print(f"  {tipo:<22} {n}")
print(f"  Tipos distintos: {len(tipos)}")

header("D", "ESTRUCTURA DE EjercicioLectura")
print("  Campos:")
for f in EJ._meta.get_fields():
    if not hasattr(f, "name"):
        continue
    tname = type(f).__name__
    rel = getattr(f, "related_model", None)
    marca = f"  -> FK({rel.__name__})" if rel is not None else ""
    print(f"    {f.name:<24} {tname:<18}{marca}")

muestra = EJ.objects.filter(tecnica_id__in=a1_ids).select_related("tecnica").first()
if muestra:
    print(f"\n  Ejemplo (id={muestra.id}):")
    for attr in ("tecnica_id", "tipo", "pregunta", "opciones", "respuesta_correcta",
                 "explicacion", "orden", "activo"):
        if hasattr(muestra, attr):
            v = str(getattr(muestra, attr))
            print(f"    {attr:<22} {v[:80]}")

header("E", "TECNICAS A1 CON <2 EJERCICIOS")
tecnicas_full = []
for t in TL.objects.filter(id__in=a1_ids).order_by("numero"):
    n_actual = ej_por_tec.get(t.id, 0)
    if n_actual < 2:
        tecnicas_full.append({
            "id": t.id, "numero": t.numero, "proceso": t.proceso,
            "titulo": (t.titulo or "")[:70],
            "n_actual": n_actual, "faltan": max(0, 2 - n_actual),
        })

print(f"  Total: {len(tecnicas_full)}")
for t in tecnicas_full[:15]:
    print(f"    #{t['numero']:>3}  [{t['proceso']:<6}]  {t['titulo'][:50]:<50}  ({t['n_actual']} ej)")

por_proceso = Counter(t["proceso"] for t in tecnicas_full)
print(f"\n  Por proceso:")
for proc, n in por_proceso.most_common():
    print(f"    {proc:<8} {n}")

header("F", "TEXTO ASOCIADO A TECNICAS A1")
tiene_texto = False
for f in TL._meta.get_fields():
    if hasattr(f, "name") and f.name == "texto":
        rel = getattr(f, "related_model", None)
        if rel:
            tiene_texto = True
            print(f"  [OK] TecnicaLectura.texto -> FK({rel.__name__})")
            break
if not tiene_texto:
    print("  [INFO] TecnicaLectura NO tiene FK a Texto (ejercicios autocontenidos)")

if TX:
    print(f"\n  Textos A1 en DB: {TX.objects.filter(nivel_mcer='A1').count()}")
    for tx in TX.objects.filter(nivel_mcer="A1").order_by("id"):
        print(f"    id={tx.id:>3}  {tx.titulo[:60]}")

header("G", "VEREDICTO")
print(f"\n  Ratio:             {ratio:.2f}")
print(f"  Faltan:            {len(a1_ids)*2 - total_ej}")
print(f"  Tecnicas a densificar: {len(tecnicas_full)}")
print(f"  Tipos actuales:    {dict(tipos)}")
print(f"  Texto asociado:    {'si' if tiene_texto else 'no'}")
print(f"\n  OK: {len(OK)}  INFO: {len(INFO)}  WARN: {len(WARN)}  FAILS: {len(FAILS)}")

if args.csv:
    path = Path(args.csv)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id","numero","proceso","titulo","n_actual","faltan"])
        w.writeheader()
        for t in tecnicas_full:
            w.writerow(t)
    print(f"\n  [OK] Plan exportado a {path} ({len(tecnicas_full)} filas)")

if args.log:
    log = Path(args.log)
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(
        f"Tecnicas A1: {len(a1_ids)}\nEjercicios A1: {total_ej}\n"
        f"Ratio: {ratio:.2f}\nFaltan: {len(a1_ids)*2-total_ej}\n",
        encoding="utf-8")
    print(f"\n  [OK] log guardado en {log}")

sys.exit(1 if FAILS else 0)