"""_audit_texto.py - Auditoria manual-asistida de UN texto.

Para cada ejercicio del texto, muestra:
  - enunciado, opciones, correcta, explicacion
  - veredicto automatico: OK / DEBIL / HUERFANO
     OK       = >=2 tokens >4 chars del ejercicio aparecen en el texto
     DEBIL    = 1 token en comun
     HUERFANO = 0 tokens en comun
  - tokens en comun (para que veas por que)

Genera un JSON editable con la estructura:
  {
    "texto_id": 47,
    "nivel": "A1",
    "titulo": "...",
    "ejercicios": [
      {"ej_id": 123, "tec": 1, "veredicto": "HUERFANO", "enunciado": "...", ...}
    ]
  }

Uso:
  python scripts/_audit_texto.py --texto 47
  python scripts/_audit_texto.py --texto 47 --json docs/audit_47.json
  python scripts/_audit_texto.py --nivel A1          # audita todos los A1
"""
import os, sys, re, json, argparse
from pathlib import Path
from collections import Counter

parser = argparse.ArgumentParser()
parser.add_argument("--texto", type=int, default=None, help="ID de un texto concreto")
parser.add_argument("--nivel", default=None, help="Auditar todos los textos de un nivel")
parser.add_argument("--json", default=None, help="Guardar JSON en esta ruta")
parser.add_argument("--umbral-ok", type=int, default=2, help="Minimo tokens en comun para OK (default 2)")
args = parser.parse_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps

EJ = apps.get_model("core", "EjercicioLectura")
TX = apps.get_model("core", "Texto")

STOPWORDS = {
    "para","como","porque","cuando","donde","sobre","entre","desde","hasta",
    "segun","texto","oracion","frase","palabra","palabras","siguiente",
    "correcta","incorrecta","verdadera","falsa","dice","menciona","aparece",
    "indica","significa","cual","que","quien","donde","cuando","por",
    "con","los","las","una","uno","del","este","esta","estos","estas",
    "mas","pero","hace","hizo","sido","tiene","tenia","segun","el","la",
    "tambien","sobre","tras","cada","otro","otra","otras","otros","mismo",
    "seleccion","multiple","nivel","tipo","pregunta","opcion","opciones",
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

def auditar_texto(tx):
    tt = tokens(tx.cuerpo or "")
    ejs = list(EJ.objects.filter(texto=tx).select_related("tecnica").order_by("id"))

    out = {
        "texto_id": tx.id,
        "nivel": tx.nivel_mcer,
        "titulo": tx.titulo,
        "tipo": getattr(tx, "tipo", None),
        "palabras": len(re.findall(r"\b[\wáéíóúñÁÉÍÓÚÑü]+\b", tx.cuerpo or "")),
        "ejercicios": [],
    }

    print()
    print("=" * 78)
    print(f"  AUDITORIA  id={tx.id}  [{tx.nivel_mcer}]  {tx.titulo}")
    print(f"  {len(ejs)} ejercicios  |  {out['palabras']} palabras  |  tipo={out['tipo']}")
    print("=" * 78)

    contadores = Counter()

    for ej in ejs:
        tj = tokens_de_ejercicio(ej)
        comunes = sorted(tj & tt)
        n = len(comunes)

        if n >= args.umbral_ok:
            veredicto = "OK"
        elif n == 1:
            veredicto = "DEBIL"
        else:
            veredicto = "HUERFANO"
        contadores[veredicto] += 1

        payload = ej.payload if isinstance(ej.payload, dict) else {}
        ops = payload.get("opciones", [])
        correcta = payload.get("correcta")
        explicacion = payload.get("explicacion", "")

        print()
        icon = {"OK": "[OK ]", "DEBIL": "[DBL]", "HUERFANO": "[HUE]"}[veredicto]
        tec_num = ej.tecnica.numero if ej.tecnica else "?"
        tec_niv = ej.tecnica.nivel_mcer if ej.tecnica else "?"
        print(f"{icon} ej.id={ej.id}  tec=#{tec_num} [{tec_niv}]  tokens={n}  comunes={comunes}")
        print(f"     Q: {ej.enunciado}")
        for i, op in enumerate(ops):
            letra = "ABCD"[i] if i < 4 else "?"
            marca = " <-- CORRECTA" if letra == correcta else ""
            print(f"       {letra}) {op}{marca}")
        if explicacion:
            print(f"     EXPL: {explicacion[:120]}{'...' if len(explicacion) > 120 else ''}")

        out["ejercicios"].append({
            "ej_id": ej.id,
            "tec_num": tec_num,
            "tec_nivel": tec_niv,
            "veredicto": veredicto,
            "tokens_comunes": comunes,
            "enunciado": ej.enunciado,
            "opciones": ops,
            "correcta": correcta,
            "explicacion": explicacion,
        })

    total = len(ejs) or 1
    print()
    print("-" * 78)
    print(f"  RESUMEN: OK={contadores['OK']}  DEBIL={contadores['DEBIL']}  HUERFANO={contadores['HUERFANO']}  "
          f"(total {len(ejs)})")
    print(f"  Coherencia estricta (OK+DEBIL): "
          f"{100.0*(contadores['OK']+contadores['DEBIL'])/total:.1f}%")
    print(f"  Coherencia laxa   (solo OK):    "
          f"{100.0*contadores['OK']/total:.1f}%")
    estado = "OK" if contadores['OK']/total >= 0.70 else ("MIXTO" if (contadores['OK']+contadores['DEBIL'])/total >= 0.70 else "MAL")
    print(f"  ESTADO: {estado}")
    print("-" * 78)

    out["resumen"] = dict(contadores)
    out["estado"] = estado
    return out

# ─── Main ───
resultados = []

if args.texto:
    tx = TX.objects.get(id=args.texto)
    resultados.append(auditar_texto(tx))
elif args.nivel:
    for tx in TX.objects.filter(nivel_mcer=args.nivel.upper()).order_by("id"):
        resultados.append(auditar_texto(tx))
else:
    print("ERROR: pasa --texto ID o --nivel A1..C2")
    sys.exit(1)

if args.json:
    out_path = ROOT / args.json if not Path(args.json).is_absolute() else Path(args.json)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    data = resultados[0] if len(resultados) == 1 else {"textos": resultados}
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"\n[OK] JSON guardado: {out_path}")

# Resumen global si varios textos
if len(resultados) > 1:
    print()
    print("=" * 78)
    print("  RESUMEN GLOBAL")
    print("=" * 78)
    for r in resultados:
        total = sum(r["resumen"].values()) or 1
        print(f"  id={r['texto_id']:>3} [{r['nivel']}]  "
              f"OK={r['resumen'].get('OK',0):>2}  DBL={r['resumen'].get('DEBIL',0):>2}  "
              f"HUE={r['resumen'].get('HUERFANO',0):>2}  -> {r['estado']}  {r['titulo'][:40]}")