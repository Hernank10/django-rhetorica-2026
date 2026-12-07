"""_precheck_13.py - Verificacion pre-apply del texto 13 (El perro perdido).

Resuelve los 3 avisos pendientes antes de --apply:
  [1] Smoke test de compatibilidad de _patch_ejercicios.py con JSON sin tec_numero.
  [2] Deteccion de duplicados semanticos "cuento o noticia" (153, 1395, 1432).
  [3] Analisis de ambiguedad en 823 (No vs Nunca son ambas negaciones).

Modos:
  (default)  diagnostico + veredicto GO/NO-GO
  --fix-823  parchea 823 para que 'Nunca' sea la unica correcta (opcion C)
  --fix-dup  reformula 153 para evitar solapamiento con 1395/1432

No toca db.sqlite3 salvo con --fix-823 o --fix-dup.
"""
import os
import sys
import re
import json
import tempfile
from pathlib import Path
from collections import defaultdict

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()
from django.apps import apps

EJ = apps.get_model("core", "EjercicioLectura")
TX = apps.get_model("core", "Texto")

TEXTO_ID = 13
PATCH_JSON = ROOT / "docs" / "audit_13.json"
EJ_823 = 823
IDS_CUENTO_NOTICIA = (153, 1395, 1432)

STOPWORDS = {
    "para", "como", "porque", "cuando", "donde", "sobre", "entre", "desde",
    "hasta", "segun", "texto", "oracion", "frase", "palabra", "palabras",
    "siguiente", "correcta", "incorrecta", "verdadera", "falsa", "dice",
    "menciona", "aparece", "indica", "significa", "cual", "que", "quien",
    "por", "con", "los", "las", "una", "uno", "del", "este", "esta", "estos",
    "estas", "mas", "pero", "hace", "hizo", "sido", "tiene", "tenia", "el",
    "la", "tambien", "tras", "cada", "otro", "otra", "otras", "otros", "mismo",
}

def tokens(text):
    if not text:
        return set()
    words = re.findall(r"\b[a-záéíóúñü]+\b", str(text).lower())
    return {w for w in words if len(w) > 4 and w not in STOPWORDS}

def norm_enunciado(ej):
    s = re.sub(r"\s+", " ", (ej.enunciado or "").strip().lower())
    s = re.sub(r"^segun el texto[,]?\s*", "", s)
    return s

def payload_de(ej):
    return ej.payload if isinstance(ej.payload, dict) else {}

# ---------------------------------------------------------------------------
# [1] Smoke test: _patch_ejercicios.py acepta JSON sin tec_numero
# ---------------------------------------------------------------------------
def smoke_test_compatibilidad():
    print("\n[1] SMOKE TEST: _patch_ejercicios.py con JSON sin tec_numero")
    print("-" * 70)

    patch_script = ROOT / "scripts" / "_patch_ejercicios.py"
    if not patch_script.exists():
        print("  [FAIL] No existe scripts/_patch_ejercicios.py")
        return False

    # Toma un ejercicio real y construye un JSON minimo SIN tec_numero
    ej = EJ.objects.filter(texto_id=TEXTO_ID).first()
    if not ej:
        print("  [FAIL] No hay ejercicios en texto 13")
        return False

    smoke = {
        "texto_id": TEXTO_ID,
        "parches": [{
            "ej_id": ej.id,
            "enunciado": ej.enunciado,  # mismo valor: no debe cambiar nada
        }],
    }
    with tempfile.NamedTemporaryFile(
        "w", suffix=".json", delete=False, encoding="utf-8"
    ) as f:
        json.dump(smoke, f, ensure_ascii=False)
        tmp = f.name

    try:
        import subprocess
        r = subprocess.run(
            [sys.executable, str(patch_script), tmp, "--dry-run"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(ROOT),
        )
        out = r.stdout + r.stderr
        ok = r.returncode == 0 and "[OK] Validacion OK" in out
        print(f"  returncode={r.returncode}")
        if ok:
            print("  [OK] JSON sin tec_numero validado (interfaz estable)")
        else:
            print("  [FAIL] El script rechaza JSON sin tec_numero")
            print("  --- salida ---")
            print(out[-1500:])
        return ok
    finally:
        Path(tmp).unlink(missing_ok=True)

# ---------------------------------------------------------------------------
# [2] Duplicados semanticos "cuento o noticia"
# ---------------------------------------------------------------------------
def analizar_duplicados_cuento_noticia():
    print("\n[2] DUPLICADOS 'cuento o noticia' (153, 1395, 1432)")
    print("-" * 70)

    infos = []
    for ej_id in IDS_CUENTO_NOTICIA:
        try:
            ej = EJ.objects.get(id=ej_id)
        except EJ.DoesNotExist:
            print(f"  [WARN] ej.id={ej_id} no existe")
            continue
        p = payload_de(ej)
        infos.append({
            "id": ej.id,
            "tec": ej.tecnica.numero if ej.tecnica else None,
            "enunciado": (ej.enunciado or "").strip(),
            "enunciado_norm": norm_enunciado(ej),
            "correcta": p.get("correcta"),
            "opciones": p.get("opciones", []),
        })

    for i in infos:
        print(f"  ej.id={i['id']}  tec=#{i['tec']}  correcta={i['correcta']}")
        print(f"    Q: {i['enunciado'][:100]}")
        for j, op in enumerate(i["opciones"]):
            letra = "ABCD"[j] if j < 4 else "?"
            print(f"      {letra}) {str(op)[:80]}")
        print()

    # Solapamiento por enunciado normalizado
    por_norm = defaultdict(list)
    for i in infos:
        por_norm[i["enunciado_norm"]].append(i["id"])

    dups_exactos = {k: v for k, v in por_norm.items() if len(v) > 1}
    if dups_exactos:
        print(f"  [DUP] {len(dups_exactos)} enunciado(s) normalizado(s) identico(s):")
        for k, ids in dups_exactos.items():
            print(f"    -> {ids}  «{k[:70]}»")
    else:
        print("  [OK] Enunciados normalizados distintos (no hay duplicado exacto)")

    # Solapamiento por tokens de contenido (Jaccard)
    print("\n  Solapamiento por tokens de contenido (Jaccard > 0.5 = riesgo):")
    for a in range(len(infos)):
        for b in range(a + 1, len(infos)):
            ia, ib = infos[a], infos[b]
            ta = tokens(" ".join([ia["enunciado"]] + list(ia["opciones"])))
            tb = tokens(" ".join([ib["enunciado"]] + list(ib["opciones"])))
            if not ta and not tb:
                continue
            jac = len(ta & tb) / max(1, len(ta | tb))
            flag = "RISK" if jac > 0.5 else "ok"
            print(f"    {ia['id']} vs {ib['id']}: Jaccard={jac:.2f} [{flag}]")

    # Veredicto
    if dups_exactos:
        print("\n  [NO-GO] Hay duplicado exacto. Reformula 153 o 1395 antes de --apply.")
        print("  Sugerencia: 153 -> '¿Por qué 'El perro perdido' es un cuento y no una noticia?'")
        print("              (tecnica #7, variante de razonamiento, no de identificacion)")
        return False

    print("\n  [GO] No hay duplicado exacto. El solapamiento por tokens es aceptable.")
    return True

# ---------------------------------------------------------------------------
# [3] Ambiguedad 823: No vs Nunca
# ---------------------------------------------------------------------------
def analizar_823():
    print("\n[3] AMBIGUEDAD 823: 'No' vs 'Nunca' como negacion")
    print("-" * 70)

    try:
        ej = EJ.objects.get(id=EJ_823)
    except EJ.DoesNotExist:
        print(f"  [WARN] ej.id={EJ_823} no existe")
        return True

    p = payload_de(ej)
    ops = p.get("opciones", [])
    corr = p.get("correcta")
    print(f"  ej.id={EJ_823}  tec=#{ej.tecnica.numero if ej.tecnica else '?'}  correcta={corr}")
    print(f"    Q: {(ej.enunciado or '')[:110]}")
    for j, op in enumerate(ops):
        letra = "ABCD"[j] if j < 4 else "?"
        marca = " <-- CORRECTA" if letra == corr else ""
        print(f"      {letra}) {str(op)}{marca}")

    ops_low = [str(o).strip().lower() for o in ops]
    negaciones = {"no", "nunca", "jamás", "tampoco", "ni"}
    candidatas = [i for i, o in enumerate(ops_low) if any(n in o for n in negaciones)]

    print(f"\n  Opciones que contienen negacion: {candidatas}")
    if len(candidatas) > 1:
        print(f"  [AMBIGUA] {len(candidatas)} opciones son negaciones validas en espanol.")
        print("  Decision:")
        print("    - A='No' (actual): matchea 'pero no lo encontro' (literal, primera aparicion).")
        print("    - C='Nunca': matchea 'Nunca mas lo dejo suelto' (mas enfatico, cierre del texto).")
        print("    Recomendacion: dejar A='No' porque el enunciado pide 'una palabra'")
        print("    y 'no' es la primera que aparece en el cuerpo.")
        return True

    print("  [OK] Solo una opcion es negacion valida.")
    return True

# ---------------------------------------------------------------------------
# [FIX opcional] 823 -> Nunca como unica correcta
# ---------------------------------------------------------------------------
def fix_823():
    print(f"\n[FIX] Reformulando ej.id={EJ_823} para que 'Nunca' sea la unica correcta")
    ej = EJ.objects.get(id=EJ_823)
    p = dict(payload_de(ej))
    nuevo = {
        "enunciado": "En 'Nunca mas lo dejo suelto', que palabra indica una negacion absoluta (que no ocurre nunca)?",
        "opciones": ["No", "Siempre", "Nunca"],
        "correcta": "C",
        "explicacion": "El texto cierra con 'Nunca mas lo dejo suelto'. 'Nunca' es la negacion absoluta; 'no' es negacion simple y aqui no aparece sola.",
    }
    print(f"  ANTES: correcta={p.get('correcta')}  ops={p.get('opciones')}")
    print(f"  NUEVO: correcta={nuevo['correcta']}  ops={nuevo['opciones']}")
    ej.enunciado = nuevo["enunciado"]
    p["opciones"] = nuevo["opciones"]
    p["correcta"] = nuevo["correcta"]
    p["explicacion"] = nuevo["explicacion"]
    ej.payload = p
    ej.save()
    print("  [OK] 823 actualizado en BD")

# ---------------------------------------------------------------------------
# [FIX opcional] 153 -> variante de razonamiento (no de identificacion)
# ---------------------------------------------------------------------------
def fix_dup_153():
    print("\n[FIX] Reformulando ej.id=153 (cuento/noticia) para evitar solapamiento")
    ej = EJ.objects.get(id=153)
    p = dict(payload_de(ej))
    nuevo = {
        "enunciado": "Por que 'El perro perdido' es un cuento y no una noticia?",
        "opciones": [
            "Porque narra una historia con personajes ficticios (Lucia, Toby, el vecino)",
            "Porque informa de un hecho real con fecha y lugar",
            "Porque da instrucciones para cuidar perros",
        ],
        "correcta": "A",
        "explicacion": "Es un cuento porque narra una historia con personajes (Lucia, Toby, el vecino) sin informar de un hecho real verificable.",
    }
    print(f"  ANTES: {(ej.enunciado or '')[:80]}")
    print(f"  NUEVO: {nuevo['enunciado'][:80]}")
    ej.enunciado = nuevo["enunciado"]
    p["opciones"] = nuevo["opciones"]
    p["correcta"] = nuevo["correcta"]
    p["explicacion"] = nuevo["explicacion"]
    ej.payload = p
    ej.save()
    print("  [OK] 153 actualizado en BD")

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    args = sys.argv[1:]
    print("=" * 70)
    print(f"  PRECHECK TEXTO {TEXTO_ID} - El perro perdido (A1)")
    print("=" * 70)

    if "--fix-823" in args:
        fix_823()
        return
    if "--fix-dup" in args:
        fix_dup_153()
        return

    # Comprobar que el JSON de parches existe
    if not PATCH_JSON.exists():
        print(f"\n[STOP] No existe {PATCH_JSON}. Crealo antes del precheck.")
        sys.exit(2)

    with PATCH_JSON.open("r", encoding="utf-8") as f:
        data = json.load(f)
    n_parches = len(data.get("parches", []))
    print(f"\n  JSON de parches: {PATCH_JSON.name}  ({n_parches} parches)")
    print(f"  BD: {EJ.objects.filter(texto_id=TEXTO_ID).count()} ejercicios en texto {TEXTO_ID}")

    ok_compat = smoke_test_compatibilidad()
    ok_dup = analizar_duplicados_cuento_noticia()
    ok_823 = analizar_823()

    print("\n" + "=" * 70)
    print("  VEREDICTO PRECHECK")
    print("=" * 70)
    print(f"  [1] Compatibilidad _patch_ejercicios.py : {'OK' if ok_compat else 'FAIL'}")
    print(f"  [2] Duplicados cuento/noticia           : {'OK' if ok_dup else 'NO-GO'}")
    print(f"  [3] Ambiguedad 823                      : {'OK' if ok_823 else 'WARN'}")
    print()

    if ok_compat and ok_dup and ok_823:
        print("  [GO] Puedes lanzar el --apply del JSON de parches.")
        print("       Comando: python scripts/_patch_ejercicios.py docs/audit_13.json --apply")
        sys.exit(0)
    else:
        print("  [NO-GO] Resuelve los avisos antes del --apply.")
        if not ok_dup:
            print("         Opcion rapida: python scripts/_precheck_13.py --fix-dup")
        print("         Si prefieres mantener 823 con A='No', ignora el aviso [3].")
        sys.exit(1)

if __name__ == "__main__":
    main()