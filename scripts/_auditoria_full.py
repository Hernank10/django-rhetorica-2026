"""_auditoria_full.py - Auditoria integral del catalogo Rhetorica+.

Consolida en un solo informe:
  [1] Integridad semantica por texto (OK/DEBIL/HUERFANO) y por nivel.
  [2] Estado de cada ejercicio: opciones, correcta, tipo, orden.
  [3] Duplicados (mismo enunciado normalizado).
  [4] Correcta fuera de rango.
  [5] Opciones con prefijo o rotadas.
  [6] Contaminacion tematica (tokens del enunciado que no estan en el cuerpo).
  [7] Coherencia laxa/estricta por texto.
  [8] Pilot test resumido.
  [9] JSON de salida en docs/auditoria_full.json.

Modos:
  (default)  informe completo por nivel
  --texto ID  solo un texto
  --nivel N   solo un nivel (A1..C2)
  --json      guardar JSON en docs/auditoria_full.json
  --verbose   listar cada ejercicio con su veredicto
"""
import os, sys, re, json, argparse
from pathlib import Path
from collections import Counter, defaultdict

parser = argparse.ArgumentParser()
parser.add_argument("--texto", type=int, default=None)
parser.add_argument("--nivel", default=None)
parser.add_argument("--json", action="store_true")
parser.add_argument("--verbose", action="store_true")
parser.add_argument("--no-color", action="store_true")
args = parser.parse_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps

EJ = apps.get_model("core", "EjercicioLectura")
TX = apps.get_model("core", "Texto")
TL = apps.get_model("core", "TecnicaLectura")

class C:
    _tty = getattr(sys.stdout, "isatty", lambda: False)()
    if args.no_color or not _tty:
        OK = DBL = HUE = BAD = HDR = RST = ""
    else:
        OK = "\033[92m"; DBL = "\033[93m"; HUE = "\033[91m"
        BAD = "\033[95m"; HDR = "\033[96m"; RST = "\033[0m"

STOPWORDS = {
    "para","como","porque","cuando","donde","sobre","entre","desde","hasta",
    "segun","texto","oracion","frase","palabra","palabras","siguiente",
    "correcta","incorrecta","verdadera","falsa","dice","menciona","aparece",
    "indica","significa","cual","que","quien","por","con","los","las","una",
    "uno","del","este","esta","estos","estas","mas","pero","hace","hizo",
    "sido","tiene","tenia","el","la","tambien","tras","cada","otro","otra",
    "otras","otros","mismo","segun","segun","texto","segun",
}

def tokens(text):
    if not text: return set()
    words = re.findall(r"\b[a-záéíóúñü]+\b", str(text).lower())
    return {w for w in words if len(w) > 4 and w not in STOPWORDS}

def tokens_ej(ej):
    partes = [ej.enunciado or ""]
    p = ej.payload if isinstance(ej.payload, dict) else {}
    for op in p.get("opciones", []) or []:
        partes.append(re.sub(r"^[A-Z]\)\s*", "", str(op)))
    partes.append(p.get("explicacion") or "")
    return tokens(" ".join(partes))

def correcta_fuera_rango(payload):
    ops = payload.get("opciones", []) or []
    if not ops and ("respuesta_esperada" in payload or "criterios" in payload):
        return False, "respuesta_abierta"
    corr = payload.get("correcta")
    if corr not in ("A","B","C","D"):
        return True, f"correcta='{corr}'"
    idx = ord(corr) - ord("A")
    if idx >= len(ops):
        return True, f"correcta='{corr}' con {len(ops)} opciones"
    return False, ""

def opciones_con_prefijo(ops):
    return any(re.match(r"^[A-Z]\)\s", str(o)) for o in ops)

def opciones_rotadas(ops):
    etiquetas = []
    for o in ops:
        s = str(o).strip()
        if len(s) >= 2 and s[0] in "ABCD" and s[1] == ")":
            etiquetas.append(s[0])
        else:
            etiquetas.append("?")
    return etiquetas != ["A","B","C","D"][:len(etiquetas)]

def contaminado(ej, tx, cuerpo_tokens):
    # Tokens "raros" del enunciado que no estan en el cuerpo
    t_enun = tokens(ej.enunciado or "")
    raros = t_enun - cuerpo_tokens
    # Si hay 3+ tokens raros (y son sustantivos/verbos, no stopwords), probable contaminacion
    return raros if len(raros) >= 3 else set()

NIVELES = ["A1","A2","B1","B2","C1","C2"]
if args.nivel: NIVELES = [args.nivel.upper()]

resultado = {
    "fecha": __import__("datetime").datetime.now().isoformat(),
    "niveles": {},
    "global": {},
}

print()
print("=" * 90)
print(f"  AUDITORIA INTEGRAL RHETORICA+  -  {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 90)

total_textos = total_ejs = 0
total_ok = total_dbl = total_hue = 0
total_sin_opciones = total_tipo_mal = total_orden_mal = 0
total_dups = total_corr_mal = total_pref = total_rot = 0
total_contaminados = 0

for nivel in NIVELES:
    textos = list(TX.objects.filter(nivel_mcer=nivel).order_by("id"))
    if args.texto:
        textos = [t for t in textos if t.id == args.texto]
    if not textos: continue

    print()
    print(f"{C.HDR}=== {nivel}  ({len(textos)} textos) ==={C.RST}")
    print()

    infos_nivel = []
    for tx in textos:
        ejs = list(EJ.objects.filter(texto=tx).select_related("tecnica").order_by("orden","id"))
        tt = tokens(tx.cuerpo or "")
        contadores = Counter()
        anomalias = []
        enunciados_norm = defaultdict(list)
        ejs_data = []

        for ej in ejs:
            p = ej.payload if isinstance(ej.payload, dict) else {}
            ops = p.get("opciones", []) or []
            tj = tokens_ej(ej)
            comunes = tj & tt
            n = len(comunes)
            if n >= 2: v = "OK"
            elif n == 1: v = "DEBIL"
            else: v = "HUERFANO"
            contadores[v] += 1

            # Comprobaciones estructurales
            sin_ops = not ops and not ("respuesta_esperada" in p or "criterios" in p)
            tipo_mal = ej.tipo not in ("multiple_choice", "verdadero_falso", "abierta")
            orden_mal = ej.orden is None

            # Correcta
            corr_mal, corr_msg = correcta_fuera_rango(p)
            # Prefijo / rotadas
            pref = opciones_con_prefijo(ops)
            rot = opciones_rotadas(ops)
            # Contaminacion
            raros = contaminado(ej, tx, tt)

            # Normalizar enunciado para duplicados
            norm = re.sub(r"\s+", " ", (ej.enunciado or "").strip().lower())
            norm = re.sub(r"^segun el texto[,]?\s*", "", norm)
            enunciados_norm[norm].append(ej.id)

            ejs_data.append({
                "ej_id": ej.id, "tec": ej.tecnica.numero if ej.tecnica else None,
                "n_comunes": n, "veredicto": v,
                "sin_ops": sin_ops, "tipo_mal": tipo_mal, "orden_mal": orden_mal,
                "corr_mal": corr_mal, "corr_msg": corr_msg,
                "pref": pref, "rot": rot, "raros": sorted(raros),
                "enunciado": (ej.enunciado or "")[:80],
            })

            if sin_ops: anomalias.append("sin_opciones")
            if tipo_mal: anomalias.append("tipo_mal")
            if orden_mal: anomalias.append("orden_none")
            if corr_mal: anomalias.append("correcta_mal")
            if pref: anomalias.append("prefijo")
            if rot: anomalias.append("rotadas")
            if raros: anomalias.append("contaminado")

        dups = {k:v for k,v in enunciados_norm.items() if len(v) > 1}

        # Totales por texto
        n_ejs = len(ejs) or 1
        pct_laxa = 100.0 * contadores["OK"] / n_ejs
        pct_estricta = 100.0 * (contadores["OK"] + contadores["DEBIL"]) / n_ejs
        if contadores["OK"]/n_ejs >= 0.70: estado = "OK"
        elif (contadores["OK"]+contadores["DEBIL"])/n_ejs >= 0.70: estado = "MIXTO"
        else: estado = "MAL"

        # Anomalias agregadas
        n_sin_ops = sum(1 for e in ejs_data if e["sin_ops"])
        n_tipo_mal = sum(1 for e in ejs_data if e["tipo_mal"])
        n_orden_mal = sum(1 for e in ejs_data if e["orden_mal"])
        n_corr_mal = sum(1 for e in ejs_data if e["corr_mal"])
        n_pref = sum(1 for e in ejs_data if e["pref"])
        n_rot = sum(1 for e in ejs_data if e["rot"])
        n_cont = sum(1 for e in ejs_data if e["raros"])

        info = {
            "id": tx.id, "titulo": tx.titulo, "nivel": tx.nivel_mcer,
            "n_ejs": len(ejs), "estado": estado,
            "pct_laxa": round(pct_laxa,1), "pct_estricta": round(pct_estricta,1),
            "contadores": dict(contadores),
            "n_dups": len(dups), "dups": dups,
            "n_sin_ops": n_sin_ops, "n_tipo_mal": n_tipo_mal, "n_orden_mal": n_orden_mal,
            "n_corr_mal": n_corr_mal, "n_pref": n_pref, "n_rot": n_rot, "n_cont": n_cont,
            "ejs": ejs_data,
        }
        infos_nivel.append(info)

        # Totales globales
        total_textos += 1
        total_ejs += len(ejs)
        if estado == "OK": total_ok += 1
        elif estado == "MIXTO": total_dbl += 1
        else: total_hue += 1
        total_sin_opciones += n_sin_ops
        total_tipo_mal += n_tipo_mal
        total_orden_mal += n_orden_mal
        total_dups += len(dups)
        total_corr_mal += n_corr_mal
        total_pref += n_pref
        total_rot += n_rot
        total_contaminados += n_cont

        # Imprimir resumen por texto
        color = {"OK": C.OK, "MIXTO": C.DBL, "MAL": C.HUE}[estado]
        print(f"  {color}[{estado:>5}]{C.RST} id={tx.id:>3}  {len(ejs):>3} ej  {pct_laxa:>5.1f}% laxa  {pct_estricta:>5.1f}% estricta  {tx.titulo[:45]}")

        # Anomalias en linea
        if anomalias:
            print(f"          [!!] sin_ops={n_sin_ops} tipo_mal={n_tipo_mal} orden_none={n_orden_mal} corr_mal={n_corr_mal} dups={len(dups)} pref={n_pref} rot={n_rot} cont={n_cont}")

        # Detalle verbose
        if args.verbose:
            for e in ejs_data:
                flag = ""
                if e["sin_ops"]: flag += " SIN_OPS"
                if e["tipo_mal"]: flag += " TIPO_MAL"
                if e["orden_mal"]: flag += " ORDEN_NONE"
                if e["corr_mal"]: flag += " CORR_MAL"
                if e["pref"]: flag += " PREF"
                if e["rot"]: flag += " ROT"
                if e["raros"]: flag += f" CONT({','.join(e['raros'][:3])})"
                print(f"            ej.id={e['ej_id']:>5}  tec=#{e['tec']}  n={e['n_comunes']}  {e['veredicto']}{flag}  Q: {e['enunciado'][:60]}")

    resultado["niveles"][nivel] = infos_nivel

# Pilot test
print()
print(f"{C.HDR}=== PILOT TEST ===")
pilot_ok = False
try:
    import subprocess
    r = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "pilot_test.py")],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT)
    )
    out = r.stdout + r.stderr
    pilot_ok = "PILOT TEST OK" in out
    # Extraer las lineas de OK
    for line in out.splitlines():
        if "[OK]" in line and ("superusuarios" in line or "profesores" in line or "estudiantes" in line or "PILOT TEST OK" in line):
            print(f"  {line.strip()}")
    if not pilot_ok:
        print(f"  {C.HUE}[MAL]{C.RST} Pilot test fallo. Revisar salida completa.")
except Exception as e:
    print(f"  {C.DBL}[WARN]{C.RST} No se pudo ejecutar pilot_test: {e}")
resultado["global"]["pilot_ok"] = pilot_ok

# Resumen global
print()
print("=" * 90)
print("  RESUMEN GLOBAL")
print("=" * 90)
print(f"  Textos totales:           {total_textos}")
print(f"  Ejercicios totales:       {total_ejs}")
print()
print(f"  {C.OK}OK:    {total_ok:>3} ({100*total_ok/max(1,total_textos):.1f}%){C.RST}")
print(f"  {C.DBL}MIXTO: {total_dbl:>3} ({100*total_dbl/max(1,total_textos):.1f}%){C.RST}")
print(f"  {C.HUE}MAL:   {total_hue:>3} ({100*total_hue/max(1,total_textos):.1f}%){C.RST}")
print()
print(f"  Ejercicios sin opciones:       {total_sin_opciones}")
print(f"  Ejercicios con tipo mal:       {total_tipo_mal}")
print(f"  Ejercicios con orden=None:     {total_orden_mal}")
print(f"  Ejercicios con correcta mal:   {total_corr_mal}")
print(f"  Ejercicios con prefijo A):     {total_pref}")
print(f"  Ejercicios con opciones rotadas: {total_rot}")
print(f"  Ejercicios contaminados (3+ tokens raros): {total_contaminados}")
print(f"  Duplicados (enunciados iguales): {total_dups}")
print()

# Veredicto final
print("  VEREDICTO:")
roturas_duras = total_sin_opciones + total_tipo_mal + total_orden_mal + total_corr_mal + total_dups
if roturas_duras == 0 and total_hue == 0 and pilot_ok:
    print(f"    {C.OK}[OK] Proyecto impecable. Nada que arreglar.{C.RST}")
elif roturas_duras == 0 and pilot_ok:
    print(f"    {C.OK}[OK] Sin roturas duras. {total_dbl} MIXTO y {total_contaminados} contaminados son cosmeticos.{C.RST}")
else:
    print(f"    {C.HUE}[MAL] {roturas_duras} roturas duras + {total_hue} MAL. Requiere re-mapeo.{C.RST}")

resultado["global"].update({
    "textos": total_textos, "ejercicios": total_ejs,
    "ok": total_ok, "mixto": total_dbl, "mal": total_hue,
    "sin_opciones": total_sin_opciones, "tipo_mal": total_tipo_mal,
    "orden_mal": total_orden_mal, "corr_mal": total_corr_mal,
    "pref": total_pref, "rot": total_rot, "contaminados": total_contaminados,
    "duplicados": total_dups, "roturas_duras": roturas_duras,
})

if args.json:
    out = ROOT / "docs" / "auditoria_full.json"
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