"""_remap_contenido_hibrido.py - Re-mapeo híbrido: Jaccard (contenido) + tipo de texto.

Algoritmo:
  1. Detecta el TIPO del ejercicio por patrones del enunciado:
     - META_ACADEMICO: IMRAD, método, resultados, hipótesis, tesis, argumentación formal
     - META_NARRATIVO: protagonista, narrador, conflicto, cronotopo, personaje
     - META_LITERARIO: metaliteratura, intertextualidad, mise en abyme, metaficción
     - META_LINGUISTICO: cohesión, deixis, registro, función del lenguaje
     - FALACIA: falacia, ad hominem, falso dilema, pendiente resbaladiza
     - CONTENIDO: el resto (preguntas sobre hechos del texto)

  2. Detecta el TIPO del texto:
     - 'academico' → META_ACADEMICO + META_LINGUISTICO
     - 'argumentativo' → FALACIA + META_ACADEMICO
     - 'informativo' → CONTENIDO + META_ACADEMICO
     - 'narrativo'/'literario' → META_NARRATIVO + META_LITERARIO
     - 'descriptivo' → CONTENIDO
     - 'dialogo' → CONTENIDO + META_NARRATIVO

  3. score = 0.7 * jaccard + 0.3 * compatibilidad_tipo
  4. Asigna al texto con mayor score. Si < umbral, cuarentena.

Modos:
  --nivel C1                # solo un nivel (default: todos)
  --apply                   # escribir cambios
  --umbral 0.03             # score mínimo (default 0.03)
  --delete-orphans          # borrar huérfanos (peligroso)
  --report-only             # solo reportar, no aplicar aunque se pase --apply
"""
import os, sys, re, json, argparse
from pathlib import Path
from collections import defaultdict, Counter

parser = argparse.ArgumentParser()
parser.add_argument("--nivel", default=None)
parser.add_argument("--apply", action="store_true")
parser.add_argument("--delete-orphans", action="store_true")
parser.add_argument("--umbral", type=float, default=0.03)
parser.add_argument("--json", action="store_true", help="Guardar reporte JSON")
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

# ─── Detección de tipo de ejercicio ─────────────────────────

PATRONES_TIPO_EJ = [
    # (tipo, patrones regex)
    ("META_ACADEMICO", [
        r"imrad", r"m[eé]todo", r"hip[oó]tesis", r"resultados", r"discusi[oó]n",
        r"estructura (del|de un) (texto|ensayo|art[ií]culo|discurso|argumentaci[oó]n)",
        r"argumentaci[oó]n por", r"tipo de argumento", r"premisa", r"silogismo",
        r"validez", r"solidez", r"conclusi[oó]n del (texto|argumento|ensayo)",
        r"tesis del (texto|autor)", r"argumento (principal|central)",
    ]),
    ("META_NARRATIVO", [
        r"protagonista", r"narrador", r"personaje (principal|secundario)",
        r"conflicto (interno|narrativo)", r"cronotopo", r"tiempo (narrativo|de la historia)",
        r"punto de vista (narrativo|del narrador)", r"voz narrativa",
        r"di[aá]logo", r"narraci[oó]n", r"escena", r"trama",
    ]),
    ("META_LITERARIO", [
        r"metaliteratura", r"metaficci[oó]n", r"mise en abyme", r"intertextualidad",
        r"cita (literaria|de autor)", r"alus i[oó]n", r"b[oó]rges", r"cort[aá]zar",
        r"quijote", r"cervantes",
    ]),
    ("META_LINGUISTICO", [
        r"cohesi[oó]n", r"coherencia", r"d[eé]ixis", r"registro (formal|informal)",
        r"funci[oó]n del lenguaje", r"conector", r"marcador (textual|discursivo)",
        r"l[eé]xico", r"sintaxis", r"pragm[aá]tica", r"acto de habla",
        r"atenuaci[oó]n", r"hedging", r"eufemismo", r"nominalizaci[oó]n",
        r"met[aá]fora conceptual", r"presuposici[oó]n",
    ]),
    ("FALACIA", [
        r"falacia", r"ad hominem", r"falso dilema", r"falsa dicotom[ií]a",
        r"pendiente resbaladiza", r"hombre de paja", r"tu quoque",
        r"generalizaci[oó]n apresurada", r"falsa causa", r"apelaci[oó]n a la (autoridad|emoci[oó]n)",
        r"falsa equivalencia", r"carga de la prueba",
    ]),
]

def detectar_tipo_ejercicio(ej):
    texto = (ej.enunciado or "").lower()
    for tipo, patrones in PATRONES_TIPO_EJ:
        for p in patrones:
            if re.search(p, texto):
                return tipo
    return "CONTENIDO"

# ─── Detección de tipo de texto ─────────────────────────────

def detectar_tipo_texto(tx):
    """Devuelve set de tipos compatibles para el texto."""
    tipo_db = (tx.tipo or "").lower()

    # Mapeo directo del campo `tipo` de la DB
    mapa = {
        "academico": {"META_ACADEMICO", "META_LINGUISTICO", "CONTENIDO"},
        "académico": {"META_ACADEMICO", "META_LINGUISTICO", "CONTENIDO"},
        "argumentativo": {"FALACIA", "META_ACADEMICO", "CONTENIDO"},
        "informativo": {"META_ACADEMICO", "CONTENIDO"},
        "narrativo": {"META_NARRATIVO", "META_LITERARIO", "CONTENIDO"},
        "literario": {"META_NARRATIVO", "META_LITERARIO", "CONTENIDO"},
        "descriptivo": {"CONTENIDO"},
        "dialogo": {"CONTENIDO", "META_NARRATIVO"},
        "diálogo": {"CONTENIDO", "META_NARRATIVO"},
        "ensayo": {"META_ACADEMICO", "META_LITERARIO", "CONTENIDO"},
        "instructivo": {"CONTENIDO", "META_ACADEMICO"},
        "opinion": {"META_ACADEMICO", "FALACIA", "CONTENIDO"},
        "opinión": {"META_ACADEMICO", "FALACIA", "CONTENIDO"},
    }
    return mapa.get(tipo_db, {"CONTENIDO", "META_ACADEMICO"})

def compatibilidad_tipo(tipo_ej, tipos_texto):
    """1.0 si el tipo del ejercicio es compatible con el texto, 0.0 si no."""
    if tipo_ej in tipos_texto:
        return 1.0
    # Compatibilidad parcial
    if tipo_ej == "CONTENIDO":
        return 0.5  # contenido genérico es parcialmente compatible con todo
    return 0.0

# ─── Cálculo del score ───────────────────────────────────────

def calcular_score(ej, tx, tj, tt):
    """score = 0.7 * jaccard + 0.3 * compatibilidad_tipo"""
    j = jaccard(tj, tt)
    tipo_ej = detectar_tipo_ejercicio(ej)
    tipos_texto = detectar_tipo_texto(tx)
    c = compatibilidad_tipo(tipo_ej, tipos_texto)
    return 0.7 * j + 0.3 * c, j, c, tipo_ej

# ─── Diagnóstico y plan ─────────────────────────────────────

def header(n, t):
    print()
    print("=" * 78)
    print(f"[{n}] {t}")
    print("=" * 78)

resultado = {}

for nivel in NIVELES:
    header("NIVEL", nivel)

    textos = list(TX.objects.filter(nivel_mcer=nivel).order_by("id"))
    ejs = list(EJ.objects.filter(tecnica__nivel_mcer=nivel).select_related("tecnica").order_by("id"))

    if not textos or not ejs:
        print(f"  [SKIP] {len(textos)} textos, {len(ejs)} ejercicios")
        continue

    print(f"  Textos: {len(textos)}  Ejercicios: {len(ejs)}")

    # Pre-calcular
    tokens_texto = {tx.id: tokens_de_texto(tx) for tx in textos}
    tipos_texto = {tx.id: detectar_tipo_texto(tx) for tx in textos}

    # Estado ANTES
    antes = defaultdict(int)
    for e in ejs:
        antes[e.texto_id] += 1

    # Plan
    cambios = []
    cuarentena = []
    sin_cambio = 0

    for ej in ejs:
        tj = tokens_de_ejercicio(ej)
        mejor_score = -1
        mejor_tx = None
        mejor_info = None

        for tx in textos:
            score, j, c, tipo_ej = calcular_score(ej, tx, tj, tokens_texto[tx.id])
            if score > mejor_score:
                mejor_score = score
                mejor_tx = tx
                mejor_info = (j, c, tipo_ej)

        if mejor_score < args.umbral:
            cuarentena.append((ej, mejor_score, mejor_info))
            continue

        if ej.texto_id != mejor_tx.id:
            cambios.append((ej, ej.texto_id, mejor_tx.id, mejor_score, mejor_info))
        else:
            sin_cambio += 1

    print(f"\n  PLAN:")
    print(f"    Cambios propuestos: {len(cambios)}")
    print(f"    Sin cambio (ya en mejor texto): {sin_cambio}")
    print(f"    Cuarentena (score < {args.umbral}): {len(cuarentena)}")

    # Muestra de cambios
    if cambios:
        print(f"\n  MUESTRA DE CAMBIOS (primeros 8):")
        for ej, old_id, new_id, score, (j, c, tipo_ej) in cambios[:8]:
            tx_old = next((t for t in textos if t.id == old_id), None)
            tx_new = next((t for t in textos if t.id == new_id), None)
            print(f"    ej.id={ej.id} tec=#{ej.tecnica.numero if ej.tecnica else '?'} tipo={tipo_ej}")
            print(f"      '{ej.enunciado[:60]}...'")
            print(f"      {tx_old.titulo[:30] if tx_old else '?'} -> {tx_new.titulo[:30] if tx_new else '?'}  "
                  f"(score={score:.3f}, jac={j:.3f}, comp={c:.1f})")

    # Muestra de cuarentena
    if cuarentena:
        print(f"\n  CUARENTENA (primeros 5):")
        for ej, score, (j, c, tipo_ej) in cuarentena[:5]:
            print(f"    ej.id={ej.id} tec=#{ej.tecnica.numero if ej.tecnica else '?'} tipo={tipo_ej}  "
                  f"score={score:.3f} jac={j:.3f} comp={c:.1f}")
            print(f"      '{ej.enunciado[:70]}'")

    # Aplicar
    if args.apply:
        with transaction.atomic():
            for ej, old_id, new_id, score, _ in cambios:
                ej.texto_id = new_id
                ej.save(update_fields=["texto"])
            if args.delete_orphans:
                for ej, _, _ in cuarentena:
                    ej.delete()
            print(f"\n  [OK] {len(cambios)} cambios aplicados")
            if args.delete_orphans:
                print(f"  [OK] {len(cuarentena)} huerfanos borrados")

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

        resultado[nivel] = {
            "cambios": len(cambios),
            "cuarentena": len(cuarentena),
            "textos_ok": total_ok,
            "textos_total": len(textos_post),
        }
    else:
        print(f"\n  DRY-RUN. Nada modificado.")
        resultado[nivel] = {
            "cambios": len(cambios),
            "cuarentena": len(cuarentena),
            "textos_ok": None,
            "textos_total": len(textos),
        }

# Resumen
header("RESUMEN", "RE-MAPEO HIBRIDO" if args.apply else "DRY-RUN")
for nivel, r in resultado.items():
    if r["textos_ok"] is not None:
        print(f"  {nivel}: {r['textos_ok']}/{r['textos_total']} textos OK  "
              f"({r['cambios']} cambios, {r['cuarentena']} cuarentena)")
    else:
        print(f"  {nivel}: {r['cambios']} cambios propuestos, {r['cuarentena']} cuarentena")

if not args.apply:
    print("\n  Para aplicar: python scripts/_remap_contenido_hibrido.py --apply")
    print("  Para solo un nivel: --nivel C1 --apply")
    print("  Para borrar cuarentena: --delete-orphans")

if args.json:
    out = ROOT / "docs" / "remap_hibrido_report.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        json.dump(resultado, f, indent=2, ensure_ascii=False, default=str)
    print(f"\n  [OK] JSON: {out}")