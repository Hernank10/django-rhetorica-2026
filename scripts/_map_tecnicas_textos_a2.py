"""_map_tecnicas_textos_a2.py - F2: redistribuir 100 tecnicas A2 entre 10 textos.

Objetivo: ~10 tecnicas/texto, sin sobrecarga.

Estrategia (v2):
  - Incluye tipos 'literario' e 'informativo' (existentes en A2)
  - Fallback: cualquier tipo no contemplado se anade al final
  - Todos los textos son candidatos; la prioridad solo desempata

DRY-RUN por defecto. --apply para escribir.
"""
import os, sys, argparse
from pathlib import Path
from collections import defaultdict

parser = argparse.ArgumentParser()
parser.add_argument("--apply", action="store_true")
parser.add_argument("--nivel", default="A2")
args = parser.parse_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
if "DJANGO_SETTINGS_MODULE" not in os.environ:
    os.environ["DJANGO_SETTINGS_MODULE"] = "django_retorica.settings.dev"
import django; django.setup()
from django.apps import apps
from django.db import transaction

TL = apps.get_model("core", "TecnicaLectura")
EJ = apps.get_model("core", "EjercicioLectura")
TX = apps.get_model("core", "Texto")

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

# ── Estado actual ──
header("A", "ESTADO ACTUAL")

textos = list(TX.objects.filter(nivel_mcer=args.nivel).order_by("orden", "id"))
print(f"  Textos {args.nivel}: {len(textos)}")
for t in textos:
    tipo = t.tipo or "(sin tipo)"
    print(f"  id={t.id:>3}  tipo={tipo:<15}  {t.titulo[:40]}")

tecnicas = list(TL.objects.filter(nivel_mcer=args.nivel).order_by("numero"))
print(f"\n  Tecnicas {args.nivel}: {len(tecnicas)}")

tec_por_texto_actual = defaultdict(set)
for ej in EJ.objects.filter(tecnica__nivel_mcer=args.nivel).values("tecnica_id", "texto_id"):
    if ej["tecnica_id"] and ej["texto_id"]:
        tec_por_texto_actual[ej["texto_id"]].add(ej["tecnica_id"])

print(f"\n  Distribucion actual (tecnicas distintas por texto):")
for t in textos:
    n = len(tec_por_texto_actual.get(t.id, set()))
    status = "OK" if n <= 15 else f"SOBRECARGA ({n})"
    print(f"    id={t.id:>3}  {t.titulo[:35]:<35}  {n:>3} tecnicas  [{status}]")

# ── Clasificacion por tipo ──
header("B", "TEXTOS POR TIPO")

textos_por_tipo = defaultdict(list)
for t in textos:
    textos_por_tipo[t.tipo or "otro"].append(t)

for tipo, lst in sorted(textos_por_tipo.items()):
    print(f"  {tipo:<15} {len(lst):>2}  {[t.id for t in lst]}")

tecnicas_por_proceso = defaultdict(list)
for t in tecnicas:
    tecnicas_por_proceso[t.proceso].append(t)

print(f"\n  Tecnicas por proceso:")
for proc in ("P1", "P2", "P3", "P4"):
    print(f"    {proc}: {len(tecnicas_por_proceso[proc])}")

# ── Prioridad por proceso (v2: incluye literario/informativo + fallback) ──
def prioridad_textos(proceso):
    if proceso == "P2":  # inferir: literario/narrativo tienen emociones
        orden = ["literario", "narrativo", "dialogo", "informativo", "descriptivo", "opinion", "instructivo"]
    elif proceso == "P3":  # reconocer: informativo/descriptivo tienen estructura clara
        orden = ["informativo", "descriptivo", "instructivo", "literario", "narrativo", "dialogo", "opinion"]
    elif proceso == "P4":  # distinguir: literario/opinion/narrativo tienen contrastes
        orden = ["literario", "opinion", "narrativo", "dialogo", "informativo", "descriptivo", "instructivo"]
    else:  # P1: cualquier texto, prioriza informativo/descriptivo (datos localizables)
        orden = ["informativo", "descriptivo", "literario", "narrativo", "dialogo", "instructivo", "opinion"]

    result = []
    seen = set()
    for tipo in orden:
        for t in textos_por_tipo.get(tipo, []):
            if t.id not in seen:
                result.append(t)
                seen.add(t.id)

    # Fallback: cualquier tipo no contemplado (por si aparece en el futuro)
    for tipo, lst in textos_por_tipo.items():
        for t in lst:
            if t.id not in seen:
                result.append(t)
                seen.add(t.id)

    return result

# ── Plan de redistribucion (todos los textos como candidatos) ──
contador = defaultdict(int)
plan = []

for proc in ("P1", "P2", "P3", "P4"):
    orden_textos = prioridad_textos(proc)
    # v2: TODOS los textos son candidatos. min() usa prioridad solo como desempate.
    for tec in tecnicas_por_proceso[proc]:
        texto_elegido = min(orden_textos, key=lambda t: (contador[t.id], orden_textos.index(t)))
        plan.append((tec, texto_elegido))
        contador[texto_elegido.id] += 1

# ── Mostrar plan ──
header("C", "DISTRIBUCION PROPUESTA")

print(f"\n  {'id':>4}  {'titulo':<40}  {'tecnicas':>8}  {'estado':<12}")
for t in textos:
    n = contador[t.id]
    status = "OK" if n <= 15 else f"SOBRECARGA ({n})"
    print(f"  {t.id:>4}  {t.titulo[:40]:<40}  {n:>8}  {status:<12}")

vacios = [t for t in textos if contador[t.id] == 0]
if vacios:
    print(f"\n  [ERROR] {len(vacios)} textos sin tecnicas: {[t.id for t in vacios]}")
    print(f"          NO aplicar hasta corregir la logica.")
else:
    print(f"\n  [OK] Ningun texto vacio")

sobrecargados_plan = [t for t in textos if contador[t.id] > 15]
if sobrecargados_plan:
    print(f"  [WARN] {len(sobrecargados_plan)} textos con >15: {[(t.id, contador[t.id]) for t in sobrecargados_plan]}")

# ── Detalle ──
header("D", "DETALLE (primeras 20 asignaciones)")
for tec, tx in plan[:20]:
    print(f"  tec #{tec.numero:>3} [{tec.proceso}] -> texto {tx.id} '{tx.titulo[:30]}'")

# ── Bloqueo defensivo ──
header("E", "APLICAR" if args.apply else "DRY-RUN")

if vacios:
    print(f"  [BLOCK] Hay {len(vacios)} textos vacios. Corrige antes de aplicar.")
    sys.exit(1)
if sobrecargados_plan:
    print(f"  [BLOCK] Hay {len(sobrecargados_plan)} textos con >15 tecnicas. Corrige antes de aplicar.")
    sys.exit(1)

if not args.apply:
    print("  DRY-RUN. Nada modificado.")
    print(f"  Cambios a aplicar: {len(plan)} asignaciones")
    print(f"  Textos afectados: {len([t for t in textos if contador[t.id] > 0])}")
    sys.exit(0)

with transaction.atomic():
    actualizados = 0
    for tec, tx in plan:
        n = EJ.objects.filter(tecnica=tec, texto__isnull=False).update(texto=tx)
        actualizados += n
    print(f"\n  [OK] {actualizados} ejercicios reasignados")

# ── Verificar ──
header("F", "VERIFICAR")

tec_por_texto_final = defaultdict(set)
for ej in EJ.objects.filter(tecnica__nivel_mcer=args.nivel).values("tecnica_id", "texto_id"):
    if ej["tecnica_id"] and ej["texto_id"]:
        tec_por_texto_final[ej["texto_id"]].add(ej["tecnica_id"])

print(f"\n  Distribucion final (tecnicas distintas por texto):")
sobrecargados = 0
for t in textos:
    n = len(tec_por_texto_final.get(t.id, set()))
    status = f"SOBRECARGA ({n})" if n > 15 else ("VACIO" if n == 0 else "OK")
    if n > 15: sobrecargados += 1
    print(f"  {t.id:>4}  {t.titulo[:40]:<40}  {n:>3} tecnicas  [{status}]")

if sobrecargados == 0:
    print(f"\n  [OK] FASE 2 {args.nivel} COMPLETA - sin sobrecarga")
else:
    print(f"\n  [WARN] {sobrecargados} textos aun sobrecargados")