"""_diag_integridad_semantica.py - Diagnóstico global de integridad semántica MCER.

Read-only. Para cada nivel (A1, A2, B1, B2, C1, C2) y cada texto, mide:
  - nº de ejercicios asignados
  - nº de ejercicios con contenido en común con el texto (tokens del enunciado+opciones correctas)
  - % de coherencia semántica real
  - técnicas asignadas (distintas y totales)
  - técnicas candidatas (por similitud de tokens con el texto) que NO tiene asignadas
  - lista de ejercicios huérfanos (sin contenido en común)

Genera un JSON con el plan de re-mapeo por nivel y por texto.

Uso:
  python scripts/_diag_integridad_semantica.py
  python scripts/_diag_integridad_semantica.py --nivel C1
  python scripts/_diag_integridad_semantica.py --json
"""
import os, sys, re, json, argparse
from pathlib import Path
from collections import defaultdict, Counter

parser = argparse.ArgumentParser()
parser.add_argument("--nivel", default=None, help="Solo un nivel (A1..C2). Default: todos")
parser.add_argument("--json", action="store_true", help="Guardar JSON en docs/")
parser.add_argument("--umbral-ok", type=float, default=0.70, help="Umbral OK (default 0.70)")
parser.add_argument("--umbral-mal", type=float, default=0.50, help="Umbral MAL (default 0.50)")
args = parser.parse_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps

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
    """Tokens del enunciado + opciones + explicación."""
    partes = [ej.enunciado or ""]
    if isinstance(ej.payload, dict):
        for op in ej.payload.get("opciones", []):
            # Limpiar prefijo "A) "
            partes.append(re.sub(r"^[A-Z]\)\s*", "", str(op)))
        partes.append(ej.payload.get("explicacion") or "")
    return tokens(" ".join(partes))

def tokens_de_texto(tx):
    return tokens(tx.cuerpo or "")

def ratio_similitud(ej, tx):
    """Jaccard entre tokens del ejercicio y tokens del texto."""
    tj = tokens_de_ejercicio(ej)
    tt = tokens_de_texto(tx)
    if not tj or not tt:
        return 0.0
    return len(tj & tt) / len(tj | tt)

def tiene_contenido_en_comun(ej, tx):
    """True si al menos 1 token (de longitud > 4) del ejercicio aparece en el texto."""
    return bool(tokens_de_ejercicio(ej) & tokens_de_texto(tx))

# ─── Diagnóstico ─────────────────────────────────────────────

resultado = {
    "fecha": __import__("datetime").datetime.now().isoformat(),
    "umbral_ok": args.umbral_ok,
    "umbral_mal": args.umbral_mal,
    "niveles": {},
}

for nivel in NIVELES:
    textos = list(TX.objects.filter(nivel_mcer=nivel).order_by("id"))
    tecnicas = list(TL.objects.filter(nivel_mcer=nivel).order_by("numero"))

    if not textos:
        continue

    # Info por texto
    textos_info = []
    total_ok = 0
    total_mal = 0

    for tx in textos:
        ejs = list(EJ.objects.filter(texto=tx).select_related("tecnica").order_by("id"))
        if not ejs:
            textos_info.append({
                "id": tx.id, "titulo": tx.titulo, "estado": "VACIO",
                "n_ej": 0, "n_coherentes": 0, "pct": 0.0,
                "tecnicas": [], "huerfanos": [],
                "candidatas_no_asignadas": [],
            })
            continue

        coherentes = [e for e in ejs if tiene_contenido_en_comun(e, tx)]
        huerfanos = [e for e in ejs if not tiene_contenido_en_comun(e, tx)]
        pct = 100.0 * len(coherentes) / len(ejs)

        if pct >= args.umbral_ok * 100:
            estado = "OK"
            total_ok += 1
        elif pct >= args.umbral_mal * 100:
            estado = "MIXTO"
        else:
            estado = "MAL"
            total_mal += 1

        tec_asignadas = sorted({e.tecnica.numero for e in ejs if e.tecnica})

        # Técnicas candidatas: las que tienen más similitud con el texto y NO están asignadas
        # (excluimos por número de técnica)
        # Para el diagnóstico, listamos las técnicas del nivel que NO están asignadas al texto
        tec_nivel_nums = {t.numero for t in tecnicas}
        tec_no_asignadas = sorted(tec_nivel_nums - set(tec_asignadas))

        textos_info.append({
            "id": tx.id,
            "titulo": tx.titulo,
            "nivel": tx.nivel_mcer,
            "palabras": len(re.findall(r"\b[\wáéíóúñÁÉÍÓÚÑü]+\b", tx.cuerpo or "")),
            "n_ej": len(ejs),
            "n_coherentes": len(coherentes),
            "pct": round(pct, 1),
            "estado": estado,
            "tecnicas_asignadas": tec_asignadas,
            "tecnicas_no_asignadas": tec_no_asignadas,
            "huerfanos": [
                {
                    "ej_id": e.id,
                    "tec": e.tecnica.numero if e.tecnica else None,
                    "enunciado": (e.enunciado or "")[:100],
                    "correcta": (e.payload or {}).get("correcta") if isinstance(e.payload, dict) else None,
                }
                for e in huerfanos
            ],
            # Ejercicios con mayor similitud con el texto (para candidatos de re-mapeo)
            "top_similitud": sorted(
                [
                    {
                        "ej_id": e.id,
                        "tec": e.tecnica.numero if e.tecnica else None,
                        "ratio": round(ratio_similitud(e, tx), 4),
                        "enunciado": (e.enunciado or "")[:80],
                    }
                    for e in ejs
                ],
                key=lambda x: -x["ratio"],
            )[:5],
        })

    # Plan de nivel
    n_textos = len(textos)
    n_ok = sum(1 for t in textos_info if t["estado"] == "OK")
    n_mixto = sum(1 for t in textos_info if t["estado"] == "MIXTO")
    n_mal = sum(1 for t in textos_info if t["estado"] == "MAL")
    n_vacio = sum(1 for t in textos_info if t["estado"] == "VACIO")

    # Técnicas huérfanas en el nivel (asignadas a un texto pero con 0 contenido en común)
    # Contamos cuántos ejercicios por técnica están huérfanos
    tec_huerfanas = Counter()
    for t in textos_info:
        for h in t["huerfanos"]:
            if h["tec"] is not None:
                tec_huerfanas[h["tec"]] += 1

    resultado["niveles"][nivel] = {
        "n_textos": n_textos,
        "n_tecnicas": len(tecnicas),
        "n_ok": n_ok, "n_mixto": n_mixto, "n_mal": n_mal, "n_vacio": n_vacio,
        "pct_ok": round(100.0 * n_ok / max(1, n_textos), 1),
        "textos": textos_info,
        "tecnicas_huerfanas": dict(tec_huerfanas.most_common()),
    }

# ─── Print ───────────────────────────────────────────────────

print()
print("=" * 78)
print("  DIAGNOSTICO DE INTEGRIDAD SEMANTICA - MCER A1-C2")
print(f"  {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 78)

for nivel in NIVELES:
    if nivel not in resultado["niveles"]:
        continue
    d = resultado["niveles"][nivel]
    print(f"\n=== {nivel} ({d['n_textos']} textos, {d['n_tecnicas']} tecnicas) ===")
    print(f"  OK: {d['n_ok']}  MIXTO: {d['n_mixto']}  MAL: {d['n_mal']}  VACIO: {d['n_vacio']}  "
          f"({d['pct_ok']}% OK)")
    print()
    print(f"  {'estado':<8} {'id':>4} {'ej':>4} {'coh':>4} {'pct':>6}  titulo")
    for t in d["textos"]:
        icon = {"OK": "OK  ", "MIXTO": "MIXTO", "MAL": "MAL ", "VACIO": "VACIO"}[t["estado"]]
        print(f"  [{icon}] {t['id']:>4} {t['n_ej']:>4} {t['n_coherentes']:>4} {t['pct']:>5.1f}%  {t['titulo'][:45]}")
        if t["huerfanos"]:
            muestra = t["huerfanos"][0]
            print(f"           huerfano ej.id={muestra['ej_id']} tec=#{muestra['tec']} '{muestra['enunciado'][:60]}'")

# ─── Resumen global ─────────────────────────────────────────

print()
print("=" * 78)
print("  RESUMEN GLOBAL")
print("=" * 78)

global_total = sum(r["n_textos"] for r in resultado["niveles"].values())
global_ok = sum(r["n_ok"] for r in resultado["niveles"].values())
global_mixto = sum(r["n_mixto"] for r in resultado["niveles"].values())
global_mal = sum(r["n_mal"] for r in resultado["niveles"].values())
global_vacio = sum(r["n_vacio"] for r in resultado["niveles"].values())

print(f"  Textos totales: {global_total}")
print(f"  OK:    {global_ok} ({100*global_ok/max(1,global_total):.1f}%)")
print(f"  MIXTO: {global_mixto} ({100*global_mixto/max(1,global_total):.1f}%)")
print(f"  MAL:   {global_mal} ({100*global_mal/max(1,global_total):.1f}%)")
print(f"  VACIO: {global_vacio}")

print()
print("  VEREDICTO:")
if global_mal + global_mixto == 0:
    print("    [OK] Integridad semantica perfecta. Nada que hacer.")
elif global_ok / max(1, global_total) >= 0.9:
    print("    [WARN] Mayoria OK. Revisar textos MIXTO/MAL uno a uno.")
else:
    print("    [MAL] Integridad semantica rota. Requiere re-mapeo global.")

# ─── JSON ───────────────────────────────────────────────────

if args.json:
    out = ROOT / "docs" / "diag_integridad_semantica.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        json.dump(resultado, f, indent=2, ensure_ascii=False)
    print(f"\n  [OK] JSON guardado: {out}")

print()