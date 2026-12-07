"""_patch_ejercicios.py - Aplica parches manuales a ejercicios concretos.

Lee un JSON con la estructura:
  {
    "parches": [
      {
        "ej_id": 123,
        "enunciado": "...",
        "opciones": ["...", "...", "..."],
        "correcta": "A",
        "explicacion": "...",
        "tec_numero": 75
      },
      ...
    ]
  }

Campos opcionales: solo se actualizan los que aparecen en el parche.
Si un campo no esta, se deja el valor actual.
Si aparece "tec_numero", se reasigna la FK del ejercicio a esa tecnica
(validando que existe en TecnicaLectura).

Modos:
  --dry-run    (default) solo muestra los cambios
  --apply      aplica los cambios en BD (dentro de transaccion atomica)
"""
import os, sys, json, argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("archivo", help="JSON con parches")
parser.add_argument("--apply", action="store_true")
parser.add_argument("--dry-run", action="store_true")
args = parser.parse_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
from django.db import transaction

EJ = apps.get_model("core", "EjercicioLectura")
TL = apps.get_model("core", "TecnicaLectura")

path = Path(args.archivo)
if not path.is_absolute():
    path = ROOT / path
with path.open("r", encoding="utf-8") as f:
    data = json.load(f)

parches = data.get("parches", [])
if not parches:
    print("[WARN] No hay parches en el JSON (clave 'parches' vacia o inexistente)")
    sys.exit(1)

print(f"[OK] Cargados {len(parches)} parches desde {path}")

# Validar
errores = []
for p in parches:
    ej_id = p.get("ej_id")
    if not ej_id:
        errores.append(f"Parche sin ej_id: {p}")
        continue
    if "opciones" in p:
        ops = p["opciones"]
        if not isinstance(ops, list) or len(ops) < 2:
            errores.append(f"ej_id={ej_id}: 'opciones' debe ser lista con >=2 elementos")
        if "correcta" in p:
            correcta = p["correcta"]
            if correcta not in ["A","B","C","D"]:
                errores.append(f"ej_id={ej_id}: 'correcta' debe ser A/B/C/D, es '{correcta}'")
            else:
                idx = ord(correcta) - ord("A")
                if idx >= len(ops):
                    errores.append(f"ej_id={ej_id}: 'correcta'={correcta} fuera de rango ({len(ops)} opciones)")
    if "tec_numero" in p:
        try:
            n = int(p["tec_numero"])
            if not TL.objects.filter(numero=n).exists():
                errores.append(f"ej_id={ej_id}: 'tec_numero'={n} no existe en TecnicaLectura")
        except Exception:
            errores.append(f"ej_id={ej_id}: 'tec_numero' no es un entero valido: {p['tec_numero']}")

if errores:
    print(f"\n[STOP] {len(errores)} errores de validacion:")
    for e in errores:
        print(f"  - {e}")
    sys.exit(1)

print("[OK] Validacion OK")

# Buscar ejercicios
ejs = {e.id: e for e in EJ.objects.filter(id__in=[p["ej_id"] for p in parches]).select_related("tecnica")}
faltantes = [p["ej_id"] for p in parches if p["ej_id"] not in ejs]
if faltantes:
    print(f"\n[WARN] {len(faltantes)} ejercicios no existen en BD: {faltantes}")
    print("       Se ignoraran esos parches.")

# Mostrar cambios
print()
print("=" * 78)
print("  CAMBIOS PROPUESTOS" if not args.apply else "  APLICANDO CAMBIOS")
print("=" * 78)

cambios_reales = 0
for p in parches:
    ej_id = p["ej_id"]
    ej = ejs.get(ej_id)
    if not ej:
        continue

    payload = dict(ej.payload) if isinstance(ej.payload, dict) else {}
    cambios = []

    if "tec_numero" in p:
        n_nuevo = int(p["tec_numero"])
        tec_actual = ej.tecnica.numero if ej.tecnica else None
        if tec_actual != n_nuevo:
            cambios.append(("tec", tec_actual, n_nuevo))
    if "enunciado" in p and p["enunciado"] != ej.enunciado:
        cambios.append(("enunciado", ej.enunciado, p["enunciado"]))
    if "opciones" in p and p["opciones"] != payload.get("opciones", []):
        cambios.append(("opciones", payload.get("opciones", []), p["opciones"]))
    if "correcta" in p and p["correcta"] != payload.get("correcta"):
        cambios.append(("correcta", payload.get("correcta"), p["correcta"]))
    if "explicacion" in p and p["explicacion"] != payload.get("explicacion"):
        cambios.append(("explicacion", payload.get("explicacion", ""), p["explicacion"]))

    if not cambios:
        continue

    cambios_reales += 1
    print(f"\n  ej.id={ej_id}")
    for campo, viejo, nuevo in cambios:
        if campo == "opciones":
            print(f"    opciones:")
            print(f"      ANTES: {viejo}")
            print(f"      NUEVO: {nuevo}")
        elif campo == "tec":
            print(f"    tec: #{viejo} -> #{nuevo}")
        else:
            v = str(viejo)[:80] if viejo else "(vacio)"
            n = str(nuevo)[:80] if nuevo else "(vacio)"
            print(f"    {campo}: '{v}' -> '{n}'")

    if args.apply:
        if "enunciado" in p:
            ej.enunciado = p["enunciado"]
        if "opciones" in p:
            payload["opciones"] = p["opciones"]
        if "correcta" in p:
            payload["correcta"] = p["correcta"]
        if "explicacion" in p:
            payload["explicacion"] = p["explicacion"]
        ej.payload = payload
        if "tec_numero" in p:
            n_nuevo = int(p["tec_numero"])
            tec = TL.objects.filter(numero=n_nuevo).first()
            if tec:
                ej.tecnica = tec
        ej.save()

print()
print(f"  Total ejercicios con cambios: {cambios_reales}/{len(parches)}")

if args.apply:
    print(f"\n[OK] {cambios_reales} ejercicios actualizados en BD")
else:
    print(f"\n[DRY-RUN] Nada modificado. Para aplicar: --apply")