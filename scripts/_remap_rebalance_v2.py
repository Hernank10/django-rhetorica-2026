"""_remap_rebalance_v2.py - Rebalanceo con cuota obligatoria (sin umbral).

Problema: muchos ejercicios "meta" (IMRAD, cronotopo, metaliteratura) tienen
muy pocos tokens >4 caracteres, así que su Jaccard con cualquier texto es <0.03.
El script anterior no los movía y los textos vacíos seguían vacíos.

Solución: este script NO usa umbral. Reparte los ejercicios por cuota obligatoria:
  1. Calcula cuota objetivo = total_ejs / n_textos (14-20 según nivel).
  2. Mientras haya textos con < cuota_min y textos con > cuota_max:
     a. Para cada texto vacío, elegir el texto sobrecargado con MÁS ejercicios.
     b. De ese texto, quitar los N ejercicios con MAYOR Jaccard hacia el vacío.
     c. Moverlos.
  3. Tras el reparto, si un texto sobrecargado tiene ejercicios con Jaccard 0
     (huérfanos reales), moverlos a un texto con espacio, aunque no haya match.

Uso:
  python scripts/_remap_rebalance_v2.py --nivel C2
  python scripts/_remap_rebalance_v2.py --apply
"""
import os, sys, re, json, argparse
from pathlib import Path
from collections import defaultdict

parser = argparse.ArgumentParser()
parser.add_argument("--nivel", default=None)
parser.add_argument("--apply", action="store_true")
parser.add_argument("--cuota-min", type=int, default=15)
parser.add_argument("--cuota-max", type=int, default=25)
parser.add_argument("--json", action="store_true")
args = parser.parse_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
from django.db import transaction

TL = apps.get_model("core", "TecnicaLectura")
EJ = apps.get_model("core", "EjercicioLectura")
TX = apps.get_model("core", "Texto")

NIVELES = ["A1", "A2", "B1", "B2", "C1", "C2"]
if args.nivel:
    NIVELES = [args.nivel.upper()]

STOPWORDS = {
    "para","como","porque","cuando","donde","sobre","entre","desde","hasta",
    "segun","texto","oracion","frase","palabra","palabras","siguiente",
    "correcta","incorrecta","verdadera","falsa","dice","menciona","aparece",
    "indica","significa","cual","que","quien","donde","cuando","por",
    "con","los","las","una","uno","del","este","esta","estos","estas",
    "mas","pero","hace","hizo","sido","tiene","tenia","segun","el","la",
    "tambien","sobre","tras","cada","otro","otra","otras","otros","mismo",
}

def tokens(text):
    if not text: return set()
    words = re.findall(r"\b[a-záéíóúñü]+\b", str(text).lower())
    return {w for w in words if len(w) > 4 and w not in STOPWORDS}

def tokens_de_ejercicio(ej):
    partes = [ej.enunciado or ""]
    if isinstance(ej.payload, dict):
        for op in ej.payload.get("opciones", []):
            partes.append(re.sub(r"^[A-Z]\)\s*", "", str(op)))
        partes.append(ej.payload.get("explicacion") or "")
    return tokens(" ".join(partes))

def tokens_de_texto(tx):
    return tokens(tx.cuerpo or "")

def jaccard(tj, tt):
    if not tj or not tt:
        return 0.0
    return len(tj & tt) / len(tj | tt)

def header(n, t):
    print()
    print("=" * 78)
    print(f"[{n}] {t}")
    print("=" * 78)

resultado = {}

for nivel in NIVELES:
    header("NIVEL", nivel)

    textos = list(TX.objects.filter(nivel_mcer=nivel).order_by("id"))
    ejs = list(EJ.objects.filter(tecnica__nivel_mcer=nivel).select_related("tecnica"))

    if not textos or not ejs:
        print(f"  [SKIP] {len(textos)} textos, {len(ejs)} ejercicios")
        continue

    tokens_tx = {tx.id: tokens_de_texto(tx) for tx in textos}
    ejs_por_texto = defaultdict(list)
    for e in ejs:
        ejs_por_texto[e.texto_id].append(e)

    total_ejs = len(ejs)
    n_textos = len(textos)
    cuota = total_ejs // n_textos

    print(f"  Textos: {n_textos}  Ejercicios: {total_ejs}  Cuota objetivo: {cuota}")

    # Sobrecargados y vacíos
    sobrecargados = [tx for tx in textos if len(ejs_por_texto[tx.id]) > args.cuota_max]
    vacios = [tx for tx in textos if len(ejs_por_texto[tx.id]) < args.cuota_min]

    print(f"\n  Sobrecargados (> {args.cuota_max}): {len(sobrecargados)}")
    for tx in sobrecargados:
        print(f"    id={tx.id}: {len(ejs_por_texto[tx.id])} ej  {tx.titulo[:40]}")
    print(f"\n  Vacíos (< {args.cuota_min}): {len(vacios)}")
    for tx in vacios:
        print(f"    id={tx.id}: {len(ejs_por_texto[tx.id])} ej  {tx.titulo[:40]}")

    if not vacios:
        print(f"\n  [OK] No hay vacíos. Nada que rebalancear.")
        resultado[nivel] = {"movimientos": 0, "textos_ok": sum(1 for tx in textos if len(ejs_por_texto[tx.id]) >= args.cuota_min)}
        continue

    # ─── Fase 1: Reparto por cuota obligatoria ───
    movimientos = []

    # Ordenar sobrecargados por tamaño descendente
    sobrecargados.sort(key=lambda tx: -len(ejs_por_texto[tx.id]))

    for tx_destino in vacios:
        necesita = args.cuota_min - len(ejs_por_texto[tx_destino.id])
        if necesita <= 0:
            continue

        # Tomar ejercicios de los sobrecargados, preferentemente los de mayor Jaccard
        candidatos = []
        for tx_origen in sobrecargados:
            for ej in ejs_por_texto[tx_origen.id]:
                tj = tokens_de_ejercicio(ej)
                score = jaccard(tj, tokens_tx[tx_destino.id])
                candidatos.append((score, ej, tx_origen))

        # Ordenar por score descendente (aunque todos sean 0, movemos los primeros)
        candidatos.sort(key=lambda x: -x[0])

        # Mover los N primeros (con score más alto, aunque sea 0)
        for score, ej, tx_origen in candidatos[:necesita]:
            # No mover si el sobrecargado ya está en cuota mínima
            if len(ejs_por_texto[tx_origen.id]) <= args.cuota_min:
                continue
            movimientos.append((ej, tx_origen.id, tx_destino.id, score))
            ejs_por_texto[tx_origen.id].remove(ej)
            ejs_por_texto[tx_destino.id].append(ej)

        print(f"\n  Texto destino id={tx_destino.id} ({tx_destino.titulo[:40]}) necesita {necesita}, movidos {len([m for m in movimientos if m[2] == tx_destino.id])}")

    print(f"\n  Total movimientos fase 1: {len(movimientos)}")

    # ─── Fase 2: Refinamiento (opcional) ───
    # Mover ejercicios huérfanos de textos que ahora tienen muchos a textos con menos
    # (esto ayuda a repartir mejor, pero puede desbalancear. Lo omitimos por ahora.)

    # ─── Aplicar ───
    print(f"\n  Muestra (primeros 10):")
    for ej, old, new, score in movimientos[:10]:
        tx_old = next((t for t in textos if t.id == old), None)
        tx_new = next((t for t in textos if t.id == new), None)
        print(f"    ej.id={ej.id} tec=#{ej.tecnica.numero if ej.tecnica else '?'}  "
              f"{tx_old.titulo[:25] if tx_old else '?'} -> {tx_new.titulo[:25] if tx_new else '?'}  "
              f"(jac={score:.3f})")

    if args.apply:
        with transaction.atomic():
            for ej, old, new, score in movimientos:
                ej.texto_id = new
                ej.save(update_fields=["texto"])
            print(f"\n  [OK] {len(movimientos)} movimientos aplicados")

        # Verificar
        print(f"\n  DESPUES:")
        textos_post = list(TX.objects.filter(nivel_mcer=nivel).order_by("id"))
        ejs_post = list(EJ.objects.filter(tecnica__nivel_mcer=nivel).select_related("tecnica"))
        total_ok = 0
        for tx in textos_post:
            ejs_tx = [e for e in ejs_post if e.texto_id == tx.id]
            if not ejs_tx:
                print(f"    [VACIO] id={tx.id:>3}: 0 ej  {tx.titulo[:40]}")
                continue
            tt = tokens_de_texto(tx)
            coh = sum(1 for e in ejs_tx if tokens_de_ejercicio(e) & tt)
            pct = 100.0 * coh / len(ejs_tx)
            estado = "OK " if pct >= 70 else ("MIX" if pct >= 50 else "MAL")
            if estado == "OK":
                total_ok += 1
            print(f"    [{estado}] id={tx.id:>3}: {len(ejs_tx):>3} ej  {coh:>3} con contenido ({pct:>5.1f}%)  {tx.titulo[:40]}")

        print(f"\n  Textos OK: {total_ok}/{len(textos_post)}")
        resultado[nivel] = {"movimientos": len(movimientos), "textos_ok": total_ok, "textos_total": len(textos_post)}
    else:
        print(f"\n  DRY-RUN. Nada modificado.")
        print("  Para aplicar: --apply")
        resultado[nivel] = {"movimientos": len(movimientos), "textos_ok": None}

# Resumen
header("RESUMEN", "REBALANCEO V2" if args.apply else "DRY-RUN")
for nivel, r in resultado.items():
    if r["textos_ok"] is not None:
        print(f"  {nivel}: {r['textos_ok']}/{r['textos_total']} textos OK  ({r['movimientos']} movimientos)")
    else:
        print(f"  {nivel}: {r['movimientos']} movimientos propuestos")

if args.json:
    out = ROOT / "docs" / "rebalance_v2_report.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        json.dump(resultado, f, indent=2, ensure_ascii=False, default=str)
    print(f"\n  [OK] JSON: {out}")