"""_fix_global.py - Diagnostico + correccion de opciones en un solo comando.

Integra:
  1. Diagnostico de prefijos ("A) ...") y opciones rotadas (B, C, D, A).
  2. Correccion automatica: quita prefijos y reordena rotadas.
  3. Recalcula `correcta` tras reordenar.
  4. Detecta duplicados (solo reporta, no borra).
  5. Verifica el delta antes/despues.

Es idempotente: si lo ejecutas dos veces, la segunda no cambia nada.

Modos:
  --nivel C1       # solo un nivel
  --texto 47       # solo un texto
  --apply          # aplicar cambios (por defecto dry-run)
  --json           # guardar JSON en docs/fix_global.json
"""
import os
import sys
import re
import json
import argparse
from pathlib import Path
from collections import Counter, defaultdict

parser = argparse.ArgumentParser()
parser.add_argument("--nivel", default=None)
parser.add_argument("--texto", type=int, default=None)
parser.add_argument("--apply", action="store_true")
parser.add_argument("--json", action="store_true")
parser.add_argument("--no-color", action="store_true")
args = parser.parse_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()
from django.apps import apps
from django.db import transaction

EJ = apps.get_model("core", "EjercicioLectura")
TX = apps.get_model("core", "Texto")

class C:
    _tty = getattr(sys.stdout, "isatty", lambda: False)()
    if args.no_color or not _tty:
        OK = DBL = HUE = BAD = HDR = RST = ""
    else:
        OK = "\033[92m"; DBL = "\033[93m"; HUE = "\033[91m"
        BAD = "\033[95m"; HDR = "\033[96m"; RST = "\033[0m"

PREFIJO_RE = re.compile(r"^([A-Z])\)\s*(.*)$", re.DOTALL)

def analizar_opciones(payload):
    if not isinstance(payload, dict):
        return None
    ops_raw = payload.get("opciones", []) or []
    if not ops_raw:
        return None
    corr_original = payload.get("correcta")

    pares = []
    for op in ops_raw:
        s = str(op).strip()
        m = PREFIJO_RE.match(s)
        if m:
            pares.append((m.group(1), m.group(2)))
        else:
            pares.append((None, s))

    tiene_prefijo = any(p[0] is not None for p in pares)
    etiquetas = [p[0] for p in pares if p[0] is not None]
    rotadas = bool(etiquetas) and etiquetas != ["A", "B", "C", "D"][:len(etiquetas)]

    if rotadas and all(p[0] for p in pares):
        pares = sorted(pares, key=lambda x: x[0])

    ops_limpias = [p[1] for p in pares]

    correcta_nueva = corr_original
    if rotadas and all(p[0] for p in pares) and corr_original in "ABCD":
        idx_orig = ord(corr_original) - ord("A")
        ops_raw_letras = []
        for op in ops_raw:
            s = str(op).strip()
            m = PREFIJO_RE.match(s)
            ops_raw_letras.append(m.group(1) if m else None)
        if idx_orig < len(ops_raw_letras) and ops_raw_letras[idx_orig]:
            etiqueta_correcta = ops_raw_letras[idx_orig]
            for i, (etq, _) in enumerate(pares):
                if etq == etiqueta_correcta:
                    correcta_nueva = "ABCD"[i]
                    break

    cambios = []
    if tiene_prefijo:
        cambios.append("sin_prefijo")
    if rotadas:
        cambios.append("reordenadas")
    if correcta_nueva != corr_original:
        cambios.append(f"correcta:{corr_original}->{correcta_nueva}")

    return {
        "tiene_prefijo": tiene_prefijo,
        "rotadas": rotadas,
        "ops_limpias": ops_limpias,
        "correcta_original": corr_original,
        "correcta_nueva": correcta_nueva,
        "cambios": cambios,
        "necesita_fix": bool(cambios),
    }

def diagnosticar_texto(tx):
    ejs = list(EJ.objects.filter(texto=tx).select_related("tecnica").order_by("id"))
    n_prefijos = n_rotadas = n_correcta_mal = n_necesitan_fix = n_duplicados = 0
    ejs_a_fixear = []
    enunciados_norm = defaultdict(list)

    for ej in ejs:
        info = analizar_opciones(ej.payload)
        if info:
            if info["tiene_prefijo"]: n_prefijos += 1
            if info["rotadas"]: n_rotadas += 1
            if info["correcta_nueva"] != info["correcta_original"]: n_correcta_mal += 1
            if info["necesita_fix"]:
                n_necesitan_fix += 1
                ejs_a_fixear.append((ej, info))
        norm = re.sub(r"\s+", " ", (ej.enunciado or "").strip().lower())
        norm = re.sub(r"^segun el texto[,]?\s*", "", norm)
        enunciados_norm[norm].append(ej.id)

    for norm, ids in enunciados_norm.items():
        if len(ids) > 1:
            n_duplicados += 1

    return {
        "id": tx.id, "titulo": tx.titulo, "nivel": tx.nivel_mcer,
        "n_ejercicios": len(ejs),
        "n_prefijos": n_prefijos, "n_rotadas": n_rotadas,
        "n_correcta_mal": n_correcta_mal, "n_necesitan_fix": n_necesitan_fix,
        "n_duplicados": n_duplicados, "ejs_a_fixear": ejs_a_fixear,
    }

NIVELES = ["A1","A2","B1","B2","C1","C2"]
if args.nivel: NIVELES = [args.nivel.upper()]

print()
print("=" * 78)
print(f"  DIAGNOSTICO + FIX GLOBAL  -  {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print(f"  Modo: {'APLICAR' if args.apply else 'DRY-RUN'}")
print("=" * 78)

resumen_antes = Counter()
detalle_niveles = {}

for nivel in NIVELES:
    textos = list(TX.objects.filter(nivel_mcer=nivel).order_by("id"))
    if args.texto:
        textos = [t for t in textos if t.id == args.texto]
    if not textos:
        continue

    print()
    print(f"{C.HDR}=== {nivel}  ({len(textos)} textos) ==={C.RST}")
    print()

    infos = []
    total_fix = total_dup = total_pref = total_rot = total_corr = 0

    for tx in textos:
        info = diagnosticar_texto(tx)
        infos.append(info)
        total_fix  += info["n_necesitan_fix"]
        total_dup  += info["n_duplicados"]
        total_pref += info["n_prefijos"]
        total_rot  += info["n_rotadas"]
        total_corr += info["n_correcta_mal"]

        icon = "OK  " if info["n_necesitan_fix"] == 0 else "FIX "
        color = C.OK if info["n_necesitan_fix"] == 0 else C.DBL
        print(
            f"  {color}[{icon}]{C.RST} id={tx.id:>3}  "
            f"{info['n_ejercicios']:>3} ej  "
            f"pref={info['n_prefijos']:>2}  "
            f"rot={info['n_rotadas']:>2}  "
            f"corr={info['n_correcta_mal']:>2}  "
            f"dup={info['n_duplicados']:>2}  "
            f"{tx.titulo[:45]}"
        )

    print()
    print(f"  SUBTOTAL {nivel}: {total_fix} ejercicios a fixear, "
          f"{total_pref} prefijos, {total_rot} rotadas, "
          f"{total_corr} correctas a recalcular, {total_dup} duplicados")

    if args.apply:
        print(f"\n  {C.DBL}Aplicando cambios en {nivel}...{C.RST}")
        cambios_aplicados = 0
        try:
            with transaction.atomic():
                for tx_info in infos:
                    for ej, info in tx_info["ejs_a_fixear"]:
                        payload = dict(ej.payload) if isinstance(ej.payload, dict) else {}
                        payload["opciones"] = info["ops_limpias"]
                        payload["correcta"] = info["correcta_nueva"]
                        ej.payload = payload
                        ej.save(update_fields=["payload"])
                        cambios_aplicados += 1
            print(f"  {C.OK}[OK]{C.RST} {cambios_aplicados} ejercicios corregidos en BD")
        except Exception as e:
            print(f"  {C.HUE}[ERROR]{C.RST} {e}")

    detalle_niveles[nivel] = infos
    resumen_antes[nivel] = {
        "textos": len(textos),
        "ejercicios_a_fixear": total_fix,
        "prefijos": total_pref,
        "rotadas": total_rot,
        "correcta_mal": total_corr,
        "duplicados": total_dup,
    }

if args.apply:
    print()
    print("=" * 78)
    print("  VERIFICACION POST-FIX")
    print("=" * 78)
    print()
    total_pendiente = total_dup_pend = 0
    for nivel in NIVELES:
        textos = list(TX.objects.filter(nivel_mcer=nivel).order_by("id"))
        if args.texto:
            textos = [t for t in textos if t.id == args.texto]
        if not textos: continue
        pendientes = dups = 0
        for tx in textos:
            info = diagnosticar_texto(tx)
            pendientes += info["n_necesitan_fix"]
            dups += info["n_duplicados"]
        total_pendiente += pendientes
        total_dup_pend += dups
        color = C.OK if pendientes == 0 else C.DBL
        print(f"  {color}{nivel}: {pendientes} ejercicios pendientes, {dups} duplicados{C.RST}")
    print()
    if total_pendiente == 0:
        print(f"  {C.OK}[OK] Todos los prefijos y rotadas estan corregidos.{C.RST}")
    else:
        print(f"  {C.DBL}[WARN] Quedan {total_pendiente} ejercicios con prefijo/rotadas.{C.RST}")
    if total_dup_pend > 0:
        print(f"  {C.DBL}[INFO] {total_dup_pend} duplicados siguen ahi (no se borran, hay que reformular a mano).{C.RST}")

if args.json:
    out = ROOT / "docs" / "fix_global.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "fecha": __import__("datetime").datetime.now().isoformat(),
        "apply": args.apply,
        "resumen": dict(resumen_antes),
        "niveles": {
            k: [
                {"id": i["id"], "titulo": i["titulo"], "n_ejercicios": i["n_ejercicios"],
                 "n_prefijos": i["n_prefijos"], "n_rotadas": i["n_rotadas"],
                 "n_correcta_mal": i["n_correcta_mal"], "n_necesitan_fix": i["n_necesitan_fix"],
                 "n_duplicados": i["n_duplicados"]}
                for i in v
            ]
            for k, v in detalle_niveles.items()
        },
    }
    with out.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"\n  [OK] JSON guardado: {out}")

print()
print("=" * 78)
print("  RESUMEN GLOBAL")
print("=" * 78)
total_textos = sum(r["textos"] for r in resumen_antes.values())
total_fix    = sum(r["ejercicios_a_fixear"] for r in resumen_antes.values())
total_pref   = sum(r["prefijos"] for r in resumen_antes.values())
total_rot    = sum(r["rotadas"] for r in resumen_antes.values())
total_corr   = sum(r["correcta_mal"] for r in resumen_antes.values())
total_dup    = sum(r["duplicados"] for r in resumen_antes.values())
print(f"  Textos analizados:        {total_textos}")
print(f"  Ejercicios a fixear:      {total_fix}")
print(f"  Prefijos 'A) ' a quitar:  {total_pref}")
print(f"  Opciones rotadas:         {total_rot}")
print(f"  correcta a recalcular:    {total_corr}")
print(f"  Duplicados detectados:    {total_dup}")
print()
if not args.apply:
    print(f"  {C.DBL}[DRY-RUN] Nada modificado. Para aplicar: --apply{C.RST}")
elif total_fix > 0:
    print(f"  {C.OK}[OK] {total_fix} ejercicios normalizados.{C.RST}")
else:
    print(f"  {C.OK}[OK] Nada que normalizar (ya estaba todo limpio).{C.RST}")
print()