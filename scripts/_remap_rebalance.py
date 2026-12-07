"""_remap_rebalance.py - Segunda pasada de re-mapeo con rebalanceo de cuotas.

Después del re-mapeo híbrido (que asigna cada ejercicio al mejor texto), este
script:

  1. Calcula la cuota objetivo por texto: 20 ejercicios (10 técnicas × 2).
  2. Detecta textos SOBRECARGADOS (n_ej > 25) y textos VACÍOS (n_ej < 10).
  3. Para cada texto sobrecargado, mueve sus N ejercicios con menor score
     a los textos vacíos que puedan recibirlos.
  4. Repite hasta que todos los textos tengan 15-25 ejercicios.

Uso:
  python scripts/_remap_rebalance.py --nivel C2
  python scripts/_remap_rebalance.py --apply
"""
import os, sys, re, json, argparse
from pathlib import Path
from collections import defaultdict

parser = argparse.ArgumentParser()
parser.add_argument("--nivel", default=None)
parser.add_argument("--apply", action="store_true")
parser.add_argument("--cuota-min", type=int, default=15)
parser.add_argument("--cuota-max", type=int, default=25)
parser.add_argument("--umbral", type=float, default=0.03)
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

    # Cuota objetivo
    total_ejs = len(ejs)
    n_textos = len(textos)
    cuota = total_ejs // n_textos  # ~20 para C1

    print(f"  Textos: {n_textos}  Ejercicios: {total_ejs}  Cuota objetivo: {cuota}")

    # Estado
    sobrecargados = [tx for tx in textos if len(ejs_por_texto[tx.id]) > args.cuota_max]
    vacios = [tx for tx in textos if len(ejs_por_texto[tx.id]) < args.cuota_min]

    print(f"\n  Sobrecargados (> {args.cuota_max}): {len(sobrecargados)}")
    for tx in sobrecargados:
        print(f"    id={tx.id}: {len(ejs_por_texto[tx.id])} ej  {tx.titulo[:40]}")
    print(f"\n  Vacíos (< {args.cuota_min}): {len(vacios)}")
    for tx in vacios:
        print(f"    id={tx.id}: {len(ejs_por_texto[tx.id])} ej  {tx.titulo[:40]}")

    if not sobrecargados or not vacios:
        print(f"\n  [OK] No hay desbalance. Nada que rebalancear.")
        continue

    # Plan de rebalanceo
    movimientos = []
    for tx_destino in vacios:
        necesita = cuota - len(ejs_por_texto[tx_destino.id])
        if necesita <= 0:
            continue
        print(f"\n  Texto destino id={tx_destino.id} ({tx_destino.titulo[:40]}) necesita {necesita} ejercicios")

        # Buscar ejercicios de los sobrecargados que sean MÁS COMPATIBLES con este texto
        candidatos = []
        for tx_origen in sobrecargados:
            for ej in ejs_por_texto[tx_origen.id]:
                tj = tokens_de_ejercicio(ej)
                score = jaccard(tj, tokens_tx[tx_destino.id])
                if score >= args.umbral:
                    candidatos.append((score, ej, tx_origen))

        candidatos.sort(key=lambda x: -x[0])

        # Mover los mejores
        for score, ej, tx_origen in candidatos[:necesita]:
            movimientos.append((ej, tx_origen.id, tx_destino.id, score))
            # Marcar para no mover dos veces
            ejs_por_texto[tx_origen.id].remove(ej)
            ejs_por_texto[tx_destino.id].append(ej)

        print(f"    Movidos: {min(necesita, len(candidatos))}  (disponibles: {len(candidatos)})")

    print(f"\n  Total movimientos: {len(movimientos)}")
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

        # Verificar después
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
    else:
        print(f"\n  DRY-RUN. Nada modificado.")
        print("  Para aplicar: --apply")