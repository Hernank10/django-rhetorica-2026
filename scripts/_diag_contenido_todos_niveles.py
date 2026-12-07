"""_diag_contenido_todos_niveles.py - Diagnostico global de los 6 niveles MCER.

Read-only. Por nivel muestra:
  - Textos: total, cuantos en rango 60-100 palabras
  - Tecnicas: total, cuantas con 0/1/2+ ejercicios
  - Ejercicios: reales vs placeholders
  - Ratio ejercicios/tecnica (objetivo 2.00)
  - Rubrica promedio (objetivo >= 4.0)

Al final: tabla resumen + priorizacion de que nivel atacar primero.

Uso:
    python scripts/_diag_contenido_todos_niveles.py
    python scripts/_diag_contenido_todos_niveles.py --solo A2
    python scripts/_diag_contenido_todos_niveles.py --export-csv
"""
import os, sys, re, csv, argparse
from pathlib import Path
from collections import Counter, defaultdict

parser = argparse.ArgumentParser()
parser.add_argument("--solo", default=None, help="Diagnosticar solo un nivel (A1..C2)")
parser.add_argument("--export-csv", action="store_true", help="Exporta resumen a docs/")
args = parser.parse_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
if "DJANGO_SETTINGS_MODULE" not in os.environ:
    os.environ["DJANGO_SETTINGS_MODULE"] = "django_retorica.settings.dev"
import django; django.setup()
from django.apps import apps

TL = apps.get_model("core", "TecnicaLectura")
EJ = apps.get_model("core", "EjercicioLectura")
TX = apps.get_model("core", "Texto")

NIVELES = ["A1", "A2", "B1", "B2", "C1", "C2"]
if args.solo:
    if args.solo not in NIVELES:
        print(f"[ERROR] Nivel invalido: {args.solo}. Validos: {NIVELES}")
        sys.exit(1)
    NIVELES = [args.solo]

PLACEHOLDER_PATTERNS = [
    r"\(repaso\)",
    r"^¿A qué técnica corresponde",
    r"corresponde esta descripción",
]

def es_placeholder(enunciado):
    if not enunciado:
        return False
    return any(re.search(p, enunciado, re.IGNORECASE) for p in PLACEHOLDER_PATTERNS)

def wc(text):
    if not text:
        return 0
    text = re.sub(r"<[^>]+>", " ", str(text))
    return len(re.findall(r"\b[\wáéíóúñÁÉÍÓÚÑü]+\b", text))

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

# Scoring (identico al de A1)
def score_a1_align(tx_id):
    tx = TX.objects.filter(id=tx_id).first() if tx_id else None
    if not tx: return 1
    w = wc(tx.cuerpo)
    if 60 <= w <= 100: return 5
    if 40 <= w < 60 or 100 < w <= 130: return 3
    return 2

def score_clarity(enunciado):
    if not enunciado: return 1
    largo = len(enunciado)
    verbs = {"localizar","inferir","reconocer","distingue","identificar",
             "localiza","infiere","reconoce","distingue","identifica",
             "buscar","encontrar","deducir","diferenciar","clasificar"}
    if any(v in enunciado.lower() for v in verbs) and 30 <= largo <= 250:
        return 5
    if largo < 20: return 2
    return 3

def score_distractors(payload):
    if not isinstance(payload, dict) or "opciones" not in payload: return 1
    opciones = payload.get("opciones", [])
    if len(opciones) != 3: return 2
    largos = [len(o) for o in opciones]
    diff = max(largos) - min(largos)
    if diff <= 20: return 5
    if diff <= 40: return 4
    return 2

def score_justification(payload):
    if not isinstance(payload, dict): return 1
    return 5 if payload.get("explicacion") else 2

# ─────────────────────────────────────────────────────────────────
# Diagnostico por nivel
# ─────────────────────────────────────────────────────────────────

resumen = {}

for nivel in NIVELES:
    header(nivel, f"NIVEL {nivel}")

    textos = list(TX.objects.filter(nivel_mcer=nivel).order_by("id"))
    tecnicas = list(TL.objects.filter(nivel_mcer=nivel).order_by("numero"))
    ejs_nivel = list(EJ.objects.filter(tecnica__nivel_mcer=nivel).select_related("tecnica"))

    # 1. Textos
    print(f"\n  --- TEXTOS ({len(textos)}) ---")
    en_rango = 0
    fuera = []
    for t in textos:
        w = wc(t.cuerpo)
        ok = 60 <= w <= 100
        en_rango += int(ok)
        if not ok:
            fuera.append((t, w))
        marca = "OK " if ok else f"FUERA ({w}w)"
        print(f"    [{marca:<12}] id={t.id:>3}  {t.titulo[:45]}")
    print(f"  En rango 60-100: {en_rango}/{len(textos)}")

    # 2. Tecnicas y ejercicios
    print(f"\n  --- TECNICAS ({len(tecnicas)}) Y EJERCICIOS ({len(ejs_nivel)}) ---")
    por_tec = Counter(e.tecnica_id for e in ejs_nivel)
    tec_0 = [t for t in tecnicas if por_tec.get(t.id, 0) == 0]
    tec_1 = [t for t in tecnicas if por_tec.get(t.id, 0) == 1]
    tec_2m = [t for t in tecnicas if por_tec.get(t.id, 0) >= 2]

    print(f"    Tecnicas con 0 ejercicios:  {len(tec_0)}")
    print(f"    Tecnicas con 1 ejercicio:   {len(tec_1)}")
    print(f"    Tecnicas con 2+ ejercicios: {len(tec_2m)}")
    ratio = len(ejs_nivel) / max(1, len(tecnicas))
    print(f"    Ratio ejercicios/tecnica:   {ratio:.2f}  (objetivo 2.00)")

    # 3. Placeholders
    placeholders = [e for e in ejs_nivel if es_placeholder(e.enunciado)]
    reales = len(ejs_nivel) - len(placeholders)
    print(f"\n  --- PLACEHOLDERS ---")
    print(f"    Ejercicios reales: {reales}")
    print(f"    Placeholders:      {len(placeholders)}")
    if placeholders:
        ph_proc = Counter(e.tecnica.proceso for e in placeholders)
        for proc in ("P1","P2","P3","P4"):
            n = ph_proc.get(proc, 0)
            if n: print(f"      {proc}: {n}")

    # 4. Mapeo texto<->tecnica
    print(f"\n  --- MAPEO TEXTO<->TECNICA ---")
    tec_por_texto = defaultdict(set)
    for e in ejs_nivel:
        if e.texto_id:
            tec_por_texto[e.texto_id].add(e.tecnica_id)
    sobrecargados = sum(1 for s in tec_por_texto.values() if len(s) > 15)
    print(f"    Textos sobrecargados (>15 tec): {sobrecargados}")

    # 5. Rubrica (solo sobre ejercicios reales)
    ejs_reales = [e for e in ejs_nivel if not es_placeholder(e.enunciado)]
    if ejs_reales:
        sc_a1 = [score_a1_align(e.texto_id) for e in ejs_reales]
        sc_cl = [score_clarity(e.enunciado) for e in ejs_reales]
        sc_di = [score_distractors(e.payload) for e in ejs_reales]
        sc_ju = [score_justification(e.payload) for e in ejs_reales]
        prom = lambda lst: sum(lst)/len(lst) if lst else 0
        prom_global = (prom(sc_a1)+prom(sc_cl)+prom(sc_di)+prom(sc_ju))/4
        bajos = sum(1 for i in range(len(ejs_reales))
                    if (sc_a1[i]+sc_cl[i]+sc_di[i]+sc_ju[i])/4 < 3.5)
        print(f"\n  --- RUBRICA ({len(ejs_reales)} reales) ---")
        print(f"    A1_align:      {prom(sc_a1):.2f}/5")
        print(f"    claridad:      {prom(sc_cl):.2f}/5")
        print(f"    distractores:  {prom(sc_di):.2f}/5")
        print(f"    justificacion: {prom(sc_ju):.2f}/5")
        print(f"    PROMEDIO:      {prom_global:.2f}/5  (objetivo >= 4.0)")
        print(f"    Ejercicios < 3.5: {bajos}")
    else:
        prom_global = 0
        bajos = 0
        print(f"\n  --- RUBRICA ---")
        print(f"    Sin ejercicios reales")

    # Guardar para resumen
    resumen[nivel] = {
        "textos": len(textos),
        "textos_ok": en_rango,
        "tecnicas": len(tecnicas),
        "ejercicios": len(ejs_nivel),
        "reales": reales,
        "placeholders": len(placeholders),
        "tec_0": len(tec_0),
        "tec_1": len(tec_1),
        "tec_2m": len(tec_2m),
        "ratio": ratio,
        "rubrica": prom_global,
        "bajos": bajos,
        "sobrecargados": sobrecargados,
    }

# ─────────────────────────────────────────────────────────────────
# Tabla resumen comparativa
# ─────────────────────────────────────────────────────────────────

header("RESUMEN", "ESTADO DE LOS 6 NIVELES MCER")

print(f"\n  {'NIVEL':<6} {'TXT':>5} {'OK':>4} {'TEC':>5} {'EJ':>5} {'REAL':>5} {'PH':>4} {'RATIO':>7} {'RUBR':>6} {'BAJ':>4} {'SOBR':>5}")
print(f"  {'-'*6} {'-'*5} {'-'*4} {'-'*5} {'-'*5} {'-'*5} {'-'*4} {'-'*7} {'-'*6} {'-'*4} {'-'*5}")
for nivel in NIVELES:
    r = resumen[nivel]
    print(f"  {nivel:<6} {r['textos']:>5} {r['textos_ok']:>4} {r['tecnicas']:>5} {r['ejercicios']:>5} {r['reales']:>5} {r['placeholders']:>4} {r['ratio']:>7.2f} {r['rubrica']:>6.2f} {r['bajos']:>4} {r['sobrecargados']:>5}")

# ─────────────────────────────────────────────────────────────────
# Priorizacion
# ─────────────────────────────────────────────────────────────────

header("PRIORIZACION", "QUE NIVEL ATACAR PRIMERO")

def score_gap(r):
    """Puntuacion de gap: mas alto = mas trabajo pendiente."""
    s = 0
    s += r["placeholders"] * 2            # placeholders pesan doble
    s += max(0, 10 - r["textos_ok"]) * 5  # faltan textos en rango
    s += max(0, 200 - r["ejercicios"])    # faltan ejercicios para ratio 2
    s += max(0, 100 - r["tec_2m"]) * 3    # tecnicas sin 2 ejercicios
    if r["rubrica"] < 4.0:
        s += int((4.0 - r["rubrica"]) * 50)
    return s

prioridades = sorted(NIVELES, key=lambda n: -score_gap(resumen[n]))

for i, nivel in enumerate(prioridades, 1):
    r = resumen[nivel]
    gap = score_gap(r)
    if gap == 0:
        estado = "COMPLETO"
    elif gap < 50:
        estado = "CASI (ajustes menores)"
    elif gap < 150:
        estado = "PARCIAL (densificar)"
    else:
        estado = "GRANDE (sprint completo)"
    print(f"\n  {i}. {nivel}  [gap={gap:>4}]  {estado}")
    pendientes = []
    if r["placeholders"]:
        pendientes.append(f"{r['placeholders']} placeholders")
    if r["textos_ok"] < 10:
        pendientes.append(f"{10 - r['textos_ok']} textos en rango")
    if r["ejercicios"] < 200:
        pendientes.append(f"{200 - r['ejercicios']} ejercicios para ratio 2.00")
    if r["tec_2m"] < 100:
        pendientes.append(f"{100 - r['tec_2m']} tecnicas sin 2do ej")
    if r["rubrica"] < 4.0 and r["rubrica"] > 0:
        pendientes.append(f"rubrica {r['rubrica']:.2f} < 4.0")
    if pendientes:
        print(f"      - " + "; ".join(pendientes))

# ─────────────────────────────────────────────────────────────────
# Export CSV
# ─────────────────────────────────────────────────────────────────

if args.export_csv:
    path = ROOT / "docs" / "diag_contenido_todos_niveles.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["nivel","textos","textos_ok","tecnicas","ejercicios","reales",
                    "placeholders","tec_0","tec_1","tec_2m","ratio","rubrica",
                    "bajos","sobrecargados","gap_score"])
        for nivel in NIVELES:
            r = resumen[nivel]
            w.writerow([nivel, r["textos"], r["textos_ok"], r["tecnicas"],
                        r["ejercicios"], r["reales"], r["placeholders"],
                        r["tec_0"], r["tec_1"], r["tec_2m"],
                        f"{r['ratio']:.2f}", f"{r['rubrica']:.2f}",
                        r["bajos"], r["sobrecargados"], score_gap(r)])
    print(f"\n  [OK] Exportado: {path}")

print()
print("  Proximo paso sugerido:")
mejor = prioridades[0]
r = resumen[mejor]
if r["placeholders"] > 0:
    print(f"    {mejor}: empezar por reemplazar placeholders (Fase 3 estilo A1)")
elif r["textos_ok"] < 10:
    print(f"    {mejor}: empezar por completar textos (Fase 1 estilo A1)")
elif r["ejercicios"] < 200:
    print(f"    {mejor}: empezar por densificar ejercicios (Fase 3 estilo A1)")
else:
    print(f"    {mejor}: solo verificar rubrica y pilot")
print()