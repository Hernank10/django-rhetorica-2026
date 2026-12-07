"""_diag_a2_payload.py - Diagnostico profundo del payload de ejercicios A2.

Responde: los 102 ejercicios A2 son rescatables (anadir explicacion) o
hay que reescribirlos (opciones mal formadas, payload sin dict, etc.)?

Uso:
    python scripts/_diag_a2_payload.py
    python scripts/_diag_a2_payload.py --nivel A2
"""
import os, sys, re, argparse
from pathlib import Path
from collections import Counter

parser = argparse.ArgumentParser()
parser.add_argument("--nivel", default="A2")
args = parser.parse_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
if "DJANGO_SETTINGS_MODULE" not in os.environ:
    os.environ["DJANGO_SETTINGS_MODULE"] = "django_retorica.settings.dev"
import django; django.setup()
from django.apps import apps

EJ = apps.get_model("core", "EjercicioLectura")

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

def es_placeholder(enunciado):
    if not enunciado: return False
    PATS = [r"\(repaso\)", r"^¿A qué técnica corresponde", r"corresponde esta descripción"]
    return any(re.search(p, enunciado, re.I) for p in PATS)

ejs = list(EJ.objects.filter(tecnica__nivel_mcer=args.nivel)
           .select_related("tecnica").order_by("tecnica__numero", "orden"))

header("1", f"INVENTARIO {args.nivel}: {len(ejs)} ejercicios")

# Schemas de payload
schemas = Counter()
for e in ejs:
    if isinstance(e.payload, dict):
        schemas[tuple(sorted(e.payload.keys()))] += 1
    else:
        schemas[f"<{type(e.payload).__name__}>"] += 1

print("\n  Schemas de payload (keys):")
for k, n in schemas.most_common():
    pct = 100 * n / len(ejs)
    print(f"    {n:>3} ({pct:>5.1f}%)  keys={k}")

# ¿Tienen opciones bien formadas?
header("2", "CALIDAD DE OPCIONES")

con_opciones_ok = 0
con_opciones_mal = 0
sin_opciones = 0
opciones_largos = []

for e in ejs:
    if not isinstance(e.payload, dict) or "opciones" not in e.payload:
        sin_opciones += 1
        continue
    ops = e.payload["opciones"]
    if not isinstance(ops, list) or len(ops) != 3:
        con_opciones_mal += 1
        continue
    con_opciones_ok += 1
    opciones_largos.append([len(o) for o in ops])

print(f"  Con 'opciones' lista de 3:      {con_opciones_ok}")
print(f"  Con 'opciones' pero != 3:        {con_opciones_mal}")
print(f"  Sin 'opciones':                  {sin_opciones}")

if opciones_largos:
    diffs = [max(ls) - min(ls) for ls in opciones_largos]
    avg_diff = sum(diffs) / len(diffs)
    print(f"\n  Diferencia media de longitud entre opciones: {avg_diff:.1f} chars")
    print(f"  (objetivo A1: <= 20 chars para distractores balanceados)")

# ¿Tienen explicacion?
header("3", "JUSTIFICACION (explicacion)")

con_expl = sum(1 for e in ejs
               if isinstance(e.payload, dict) and e.payload.get("explicacion"))
print(f"  Con 'explicacion': {con_expl}/{len(ejs)}")

# ¿Tienen correcta?
header("4", "CAMPO 'correcta'")

con_corr = sum(1 for e in ejs
               if isinstance(e.payload, dict) and e.payload.get("correcta"))
print(f"  Con 'correcta': {con_corr}/{len(ejs)}")

# Placeholders residuales
header("5", "PLACEHOLDERS RESIDUALES")

ph = [e for e in ejs if es_placeholder(e.enunciado)]
print(f"  Placeholders: {len(ph)}/{len(ejs)}")

# Muestra de los primeros 8 ejercicios (crudos)
header("6", "MUESTRA CRUDA (primeros 8)")

for e in ejs[:8]:
    print(f"\n  id={e.id}  tec=#{e.tecnica.numero}  tipo={e.tipo!r}  texto_id={e.texto_id}")
    print(f"    enunciado: {e.enunciado[:80]}")
    if isinstance(e.payload, dict):
        for k, v in e.payload.items():
            vs = str(v)
            print(f"    {k}: {vs[:100]}")
    else:
        print(f"    payload: {str(e.payload)[:200]}")

# Veredicto
header("VEREDICTO", "RESCATABLES O REESCRIBIR")

if con_opciones_ok == len(ejs) and con_corr == len(ejs) and con_expl == len(ejs):
    print("  -> RESCATABLES. Los 102 ejercicios ya tienen opciones+correcta+explicacion.")
    print("     Plan A2: solo densificar a 200 (crear 98 nuevos) + verificar textos.")
elif con_opciones_ok == len(ejs) and con_corr == len(ejs) and con_expl == 0:
    print("  -> MIGRACION LIGERA. Falta solo 'explicacion' en los 102.")
    print("     Plan A2: script que anade explicacion a 102 + crear 98 nuevos.")
elif con_opciones_ok > len(ejs) * 0.7:
    print(f"  -> MIGRACION MEDIA. {con_opciones_ok} OK, {len(ejs) - con_opciones_ok} a arreglar.")
    print("     Plan A2: normalizar payloads + densificar a 200.")
else:
    print(f"  -> REESCRIBIR. Solo {con_opciones_ok}/{len(ejs)} payloads bien formados.")
    print("     Plan A2: reescribir los 102 con formato A1 {opciones, correcta, explicacion}.")
    print("     Luego densificar a 200.")

print()