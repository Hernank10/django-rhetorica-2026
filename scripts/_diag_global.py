"""_diag_global.py - Diagnostico global read-only del proyecto Rhetorica+."""
import os, sys, re, json, argparse
from pathlib import Path
from collections import Counter, defaultdict

parser = argparse.ArgumentParser()
parser.add_argument("--nivel", default=None)
parser.add_argument("--texto", type=int, default=None)
parser.add_argument("--json", action="store_true")
parser.add_argument("--no-color", action="store_true")
parser.add_argument("--umbral-ok", type=int, default=2)
args = parser.parse_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()
from django.apps import apps

TL = apps.get_model("core", "TecnicaLectura")
EJ = apps.get_model("core", "EjercicioLectura")
TX = apps.get_model("core", "Texto")

class C:
    if args.no_color or not getattr(sys.stdout, "isatty", lambda: False)():
        OK = DBL = HUE = BAD = HDR = RST = ""
    else:
        OK = "\033[92m"; DBL = "\033[93m"; HUE = "\033[91m"
        BAD = "\033[95m"; HDR = "\033[96m"; RST = "\033[0m"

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
    payload = ej.payload if isinstance(ej.payload, dict) else {}
    for op in payload.get("opciones", []):
        partes.append(re.sub(r"^[A-Z]\)\s*", "", str(op)))
    partes.append(payload.get("explicacion") or "")
    return tokens(" ".join(partes))

def tokens_de_texto(tx):
    return tokens(tx.cuerpo or "")

def opciones_tienen_prefijo(ops):
    for op in ops:
        if re.match(r"^[A-Z]\)\s", str(op)): return True
    return False

def opciones_estan_rotadas(ops):
    etiquetas = []
    for op in ops:
        s = str(op).strip()
        if len(s) >= 2 and s[0] in "ABCD" and s[1] == ")":
            etiquetas.append(s[0])
        else:
            etiquetas.append("?")
    esperado = ["A","B","C","D"][:len(etiquetas)]
    return etiquetas != esperado

def correcta_fuera_de_rango(payload):
    ops = payload.get("opciones", []) or []
    # Ejercicios de respuesta abierta / rubrica: no aplican A/B/C/D
    if not ops and ("respuesta_esperada" in payload or "criterios" in payload):
        return False, "respuesta_abierta (no aplica)"
    corr = payload.get("correcta")
    if corr not in ("A","B","C","D"):
        return True, f"correcta='{corr}' no es A/B/C/D"
    idx = ord(corr) - ord("A")
    if idx >= len(ops):
        return True, f"correcta='{corr}' con solo {len(ops)} opciones"
    return False, ""

def inventario_texto(tx):
    ejs = list(EJ.objects.filter(texto=tx).select_related("tecnica").order_by("id"))
    tt = tokens_de_texto(tx)
    n_palabras = len(re.findall(r"\b[\wáéíóúñÁÉÍÓÚÑü]+\b", tx.cuerpo or ""))
    contadores = Counter()
    ejs_info = []
    enunciados_norm = defaultdict(list)
    for ej in ejs:
        payload = ej.payload if isinstance(ej.payload, dict) else {}
        tj = tokens_de_ejercicio(ej)
        comunes = sorted(tj & tt)
        n = len(comunes)
        if n >= args.umbral_ok: veredicto = "OK"
        elif n == 1: veredicto = "DEBIL"
        else: veredicto = "HUERFANO"
        contadores[veredicto] += 1
        ops = payload.get("opciones", []) or []
        tiene_prefijo = opciones_tienen_prefijo(ops)
        rotadas = opciones_estan_rotadas(ops)
        corr_mal, corr_msg = correcta_fuera_de_rango(payload)
        norm = re.sub(r"\s+", " ", (ej.enunciado or "").strip().lower())
        norm = re.sub(r"^segun el texto[,]?\s*", "", norm)
        enunciados_norm[norm].append(ej.id)
        ejs_info.append({
            "ej_id": ej.id,
            "tec_num": ej.tecnica.numero if ej.tecnica else None,
            "tec_nivel": ej.tecnica.nivel_mcer if ej.tecnica else None,
            "veredicto": veredicto,
            "n_tokens_comunes": n,
            "tokens_comunes": comunes,
            "enunciado": ej.enunciado or "",
            "opciones": ops,
            "correcta": payload.get("correcta"),
            "tiene_prefijo": tiene_prefijo,
            "rotadas": rotadas,
            "correcta_fuera_rango": corr_mal,
            "correcta_msg": corr_msg,
        })
    duplicados = {k:v for k,v in enunciados_norm.items() if len(v) > 1}
    total = len(ejs) or 1
    pct_estricta = 100.0*(contadores["OK"]+contadores["DEBIL"])/total
    pct_laxa = 100.0*contadores["OK"]/total
    if contadores["OK"]/total >= 0.70: estado = "OK"
    elif (contadores["OK"]+contadores["DEBIL"])/total >= 0.70: estado = "MIXTO"
    else: estado = "MAL"
    return {
        "id": tx.id, "titulo": tx.titulo, "nivel": tx.nivel_mcer,
        "tipo": getattr(tx,"tipo",None), "n_palabras": n_palabras,
        "n_ejercicios": len(ejs),
        "n_tecnicas_distintas": len({e.tecnica.numero for e in ejs if e.tecnica}),
        "contadores": dict(contadores),
        "pct_estricta": round(pct_estricta,1), "pct_laxa": round(pct_laxa,1),
        "estado": estado, "ejercicios": ejs_info,
        "duplicados": dict(duplicados), "n_duplicados": len(duplicados),
        "n_prefijos": sum(1 for e in ejs_info if e["tiene_prefijo"]),
        "n_rotadas": sum(1 for e in ejs_info if e["rotadas"]),
        "n_correcta_mal": sum(1 for e in ejs_info if e["correcta_fuera_rango"]),
    }

def diagnosticar_pilot_test():
    pilot_path = ROOT / "scripts" / "pilot_test.py"
    if not pilot_path.exists():
        return {"existe": False, "msg": "scripts/pilot_test.py no encontrado"}
    contenido = pilot_path.read_text(encoding="utf-8", errors="ignore")
    ej_ids = set()
    for m in re.finditer(r"EjercicioLectura\.objects\.get\(id\s*=\s*(\d+)\)", contenido):
        ej_ids.add(int(m.group(1)))
    for m in re.finditer(r"ejercicio_id['\"]?\s*[:=]\s*(\d+)", contenido):
        ej_ids.add(int(m.group(1)))
    for m in re.finditer(r"ej_id\s*[:=]\s*(\d+)", contenido):
        ej_ids.add(int(m.group(1)))
    for m in re.finditer(r"\b(\d{2,4})\s*:\s*['\"][ABCD]['\"]", contenido):
        ej_ids.add(int(m.group(1)))
    if not ej_ids: ej_ids = {135}
    resultados = []
    for ej_id in sorted(ej_ids):
        try: ej = EJ.objects.get(id=ej_id)
        except EJ.DoesNotExist:
            resultados.append({"ej_id": ej_id, "existe": False, "msg": "no existe en BD"})
            continue
        payload = ej.payload if isinstance(ej.payload, dict) else {}
        correcta_real = payload.get("correcta")
        texto_titulo = ""
        try: texto_titulo = TX.objects.get(id=ej.texto_id).titulo
        except TX.DoesNotExist: pass
        respuesta_test = None
        m = re.search(r"ejercicio_id['\"]?\s*[:=]\s*%d[^}]*?respuesta['\"]?\s*[:=]\s*['\"]([ABCD])['\"]" % ej_id, contenido)
        if m: respuesta_test = m.group(1)
        if not respuesta_test:
            m = re.search(r"respuesta['\"]?\s*[:=]\s*['\"]([ABCD])['\"][^}]*?ejercicio_id['\"]?\s*[:=]\s*%d" % ej_id, contenido)
            if m: respuesta_test = m.group(1)
        if not respuesta_test:
            m = re.search(r"\b%d\s*:\s*['\"]([ABCD])['\"]" % ej_id, contenido)
            if m: respuesta_test = m.group(1)
        match = (respuesta_test == correcta_real) if respuesta_test else None
        resultados.append({
            "ej_id": ej_id, "existe": True, "texto_id": ej.texto_id,
            "texto_titulo": texto_titulo, "correcta_real": correcta_real,
            "respuesta_test": respuesta_test, "match": match,
        })
    return {"existe": True, "resultados": resultados}

NIVELES = ["A1","A2","B1","B2","C1","C2"]
if args.nivel: NIVELES = [args.nivel.upper()]

resultado = {
    "fecha": __import__("datetime").datetime.now().isoformat(),
    "umbral_ok": args.umbral_ok, "niveles": {}, "pilot_test": None,
}

print()
print("="*78)
print(f"  DIAGNOSTICO GLOBAL RHETORICA+  -  {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*78)

for nivel in NIVELES:
    textos = list(TX.objects.filter(nivel_mcer=nivel).order_by("id"))
    if args.texto: textos = [t for t in textos if t.id == args.texto]
    if not textos: continue
    print()
    print(f"{C.HDR}=== {nivel}  ({len(textos)} textos) ==={C.RST}")
    print()
    infos = []
    for tx in textos:
        info = inventario_texto(tx)
        infos.append(info)
        icon = {"OK": f"{C.OK}[OK  ]", "MIXTO": f"{C.DBL}[MIXT]", "MAL": f"{C.HUE}[MAL ]"}[info["estado"]]
        c = info["contadores"]
        print(f"  {icon}{C.RST} id={tx.id:>3}  {info['n_ejercicios']:>3} ej  {info['pct_laxa']:>5.1f}% laxa  {info['pct_estricta']:>5.1f}% estricta  OK={c.get('OK',0):>2} DBL={c.get('DEBIL',0):>2} HUE={c.get('HUERFANO',0):>2}  {tx.titulo[:45]}")
        anomalias = []
        if info["n_duplicados"] > 0: anomalias.append(f"{C.BAD}{info['n_duplicados']} duplicados{C.RST}")
        if info["n_prefijos"] > 0: anomalias.append(f"{C.BAD}{info['n_prefijos']} con prefijo{C.RST}")
        if info["n_rotadas"] > 0: anomalias.append(f"{C.BAD}{info['n_rotadas']} rotadas{C.RST}")
        if info["n_correcta_mal"] > 0: anomalias.append(f"{C.BAD}{info['n_correcta_mal']} correcta fuera rango{C.RST}")
        if anomalias: print(f"        [!!] {' | '.join(anomalias)}")
        for norm, ids in info["duplicados"].items():
            print(f"        -> duplicado: {ids}  «{norm[:60]}»")
    resultado["niveles"][nivel] = {"n_textos": len(textos), "textos": infos}

print()
print(f"{C.HDR}=== PILOT TEST ===")
print(f"  Diagnostico del ej.id hardcodeado en scripts/pilot_test.py{C.RST}")
print()

pt = diagnosticar_pilot_test()
resultado["pilot_test"] = pt
if not pt.get("existe"):
    print(f"  {C.DBL}[WARN]{C.RST} {pt.get('msg')}")
else:
    for r in pt["resultados"]:
        if not r["existe"]:
            print(f"  {C.HUE}[ERR ]{C.RST} ej.id={r['ej_id']} no existe en BD")
            continue
        match = r["match"]
        if match is True: icon = f"{C.OK}[OK  ]"
        elif match is False: icon = f"{C.HUE}[FALLA]"
        else: icon = f"{C.DBL}[????]"
        print(f"  {icon}{C.RST} ej.id={r['ej_id']}  texto={r['texto_id']} «{r['texto_titulo'][:40]}»  correcta_real={r['correcta_real']}  respuesta_test={r['respuesta_test'] or '(no detectada)'}  match={match}")

print()
print("="*78)
print("  RESUMEN GLOBAL")
print("="*78)
total_textos = total_ok = total_mixto = total_mal = 0
total_dup = total_pref = total_rot = total_corr = 0
pilot_falla = 0
for nivel, d in resultado["niveles"].items():
    for t in d["textos"]:
        total_textos += 1
        if t["estado"] == "OK": total_ok += 1
        elif t["estado"] == "MIXTO": total_mixto += 1
        else: total_mal += 1
        total_dup += t["n_duplicados"]
        total_pref += t["n_prefijos"]
        total_rot += t["n_rotadas"]
        total_corr += t["n_correcta_mal"]
if pt.get("existe"):
    for r in pt.get("resultados", []):
        if r.get("match") is False: pilot_falla += 1
print(f"  Textos totales: {total_textos}")
print(f"  {C.OK}OK:    {total_ok} ({100*total_ok/max(1,total_textos):.1f}%){C.RST}")
print(f"  {C.DBL}MIXTO: {total_mixto} ({100*total_mixto/max(1,total_textos):.1f}%){C.RST}")
print(f"  {C.HUE}MAL:   {total_mal} ({100*total_mal/max(1,total_textos):.1f}%){C.RST}")
print()
print(f"  Duplicados:              {total_dup}")
print(f"  Opciones con prefijo:    {total_pref}")
print(f"  Opciones rotadas:        {total_rot}")
print(f"  correcta fuera de rango: {total_corr}")
print(f"  pilot_test fallos:       {pilot_falla}")
print()
print("  VEREDICTO:")
if total_mal == 0 and total_mixto == 0 and total_dup == 0 and total_rot == 0 and total_corr == 0 and pilot_falla == 0:
    print(f"    {C.OK}[OK] Proyecto impecable. Nada que arreglar.{C.RST}")
elif total_ok / max(1, total_textos) >= 0.90:
    print(f"    {C.DBL}[WARN] Mayoria OK. Revisar MIXTO/MAL y anomalias.{C.RST}")
else:
    print(f"    {C.HUE}[MAL] Integridad rota. Requiere re-mapeo global.{C.RST}")

if args.json:
    out = ROOT / "docs" / "diag_global.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    def _sanitize(o):
        if isinstance(o, dict): return {k: _sanitize(v) for k,v in o.items()}
        if isinstance(o, list): return [_sanitize(v) for v in o]
        if isinstance(o, set): return sorted(o)
        return o
    with out.open("w", encoding="utf-8") as f:
        json.dump(_sanitize(resultado), f, indent=2, ensure_ascii=False)
    print(f"\n  [OK] JSON guardado: {out}")
print()