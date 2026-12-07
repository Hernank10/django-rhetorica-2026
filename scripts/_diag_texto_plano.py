"""_diag_texto_plano.py - Tildes en texto visible (diccionario limpio v2)"""
import sys, re
from pathlib import Path
from datetime import datetime

cwd = Path.cwd()
INCLUIR_DIRS = [
    cwd / "core" / "templates" / "core" / "estudiante",
    cwd / "core" / "templates" / "core" / "lectura",
    cwd / "core" / "templates" / "core" / "redaccion",
]
INCLUIR_FILES = [
    cwd / "core" / "templates" / "core" / "certificaciones_lista.html",
    cwd / "core" / "templates" / "core" / "dashboard_estudiante.html",
    cwd / "core" / "templates" / "core" / "tecnicas.html",
]

# Diccionario LIMPIO: solo palabras que SIEMPRE llevan tilde
TILDES = [
    (r"\bmodulo\b", "módulo"),
    (r"\bmodulos\b", "módulos"),
    (r"\bnumero\b", "número"),
    (r"\btitulo\b", "título"),
    (r"\bcategoria\b", "categoría"),
    (r"\bteoria\b", "teoría"),
    (r"\bexplicacion\b", "explicación"),
    (r"\bcalificacion\b", "calificación"),
    (r"\bconstruccion\b", "construcción"),
    (r"\bsubordinacion\b", "subordinación"),
    (r"\bexposicion\b", "exposición"),
    (r"\bprogresion\b", "progresión"),
    (r"\bargumentacion\b", "argumentación"),
    (r"\bcomprension\b", "comprensión"),
    (r"\bprecision\b", "precisión"),
    (r"\bmayoria\b", "mayoría"),
    (r"\bsabados\b", "sábados"),
    (r"\bmaratonicas\b", "maratónicas"),
    (r"\bautomaticamente\b", "automáticamente"),
    (r"\brapido\b", "rápido"),
    (r"\brapida\b", "rápida"),
    (r"\bultimo\b", "último"),
    (r"\bultima\b", "última"),
    (r"\bdisposicion\b", "disposición"),
    (r"\binformacion\b", "información"),
    (r"\beducacion\b", "educación"),
    (r"\banalisis\b", "análisis"),
    (r"\bdiagnostico\b", "diagnóstico"),
    (r"\bmetodo\b", "método"),
    (r"\bmetodos\b", "métodos"),
    (r"\bpagina\b", "página"),
    (r"\bpaginas\b", "páginas"),
    (r"\bcodigo\b", "código"),
    (r"\bcodigos\b", "códigos"),
    (r"\bacademico\b", "académico"),
    (r"\bacademica\b", "académica"),
    (r"\basignacion\b", "asignación"),
    (r"\bconexion\b", "conexión"),
    (r"\bdireccion\b", "dirección"),
    (r"\boperacion\b", "operación"),
    (r"\bsolucion\b", "solución"),
    (r"\bversion\b", "versión"),
    (r"\bdecision\b", "decisión"),
    (r"\brevision\b", "revisión"),
    (r"\bdescripcion\b", "descripción"),
    (r"\binstruccion\b", "instrucción"),
    (r"\bejecucion\b", "ejecución"),
    (r"\bevaluacion\b", "evaluación"),
    (r"\bautoevaluacion\b", "autoevaluación"),
    (r"\bexamenes\b", "exámenes"),
    (r"\barbol\b", "árbol"),
    (r"\bfacil\b", "fácil"),
    (r"\bdificil\b", "difícil"),
    (r"\butil\b", "útil"),
    (r"\bhabito\b", "hábito"),
    (r"\bpublico\b", "público"),
    (r"\bbasico\b", "básico"),
    (r"\bbasica\b", "básica"),
    (r"\bobten\b", "obtén"),
]

EXCLUIR = {".git", "node_modules", "__pycache__", ".venv", "venv", "env",
           "backups", "audit_dumps", "static", "media"}

def es_visible(txt, start, end):
    pre = txt[:start]
    for opener, closer in [("{{", "}}"), ("{%", "%}")]:
        if pre.rfind(opener) > pre.rfind(closer):
            return False
    if pre.rfind("<script", 0, start) > pre.rfind("</script>", 0, start):
        return False
    if pre.rfind("<style", 0, start) > pre.rfind("</style>", 0, start):
        return False
    if pre.rfind("<!--") > pre.rfind("-->"):
        return False
    wa = txt[max(0, start - 200):start]
    wd = txt[end:end + 200]
    if re.search(r'=\s*["\']([^"\']*)$', wa) and re.search(r'^([^"\']*)["\']', wd):
        return False
    if pre.rfind("<") > pre.rfind(">"):
        return False
    return True

archivos = []
for d in INCLUIR_DIRS:
    if d.exists():
        archivos.extend(sorted(d.glob("*.html")))
for f in INCLUIR_FILES:
    if f.exists() and f not in archivos:
        archivos.append(f)

print("=" * 78)
print("DIAG: tildes en texto plano del modulo MCER (v2)")
print("=" * 78)
print(f"\nArchivos a auditar: {len(archivos)}")

hallazgos = []
for p in archivos:
    try:
        txt = p.read_bytes().decode("utf-8", errors="replace")
    except Exception:
        continue
    for patron, sugerido in TILDES:
        for m in re.finditer(patron, txt):
            if es_visible(txt, m.start(), m.end()):
                line_no = txt[:m.start()].count("\n") + 1
                ctx = txt[max(0, m.start()-80):min(len(txt), m.end()+80)].replace("\r", "").replace("\n", " ").strip()
                hallazgos.append({"archivo": p.name, "linea": line_no,
                                  "encontrado": m.group(0), "sugerido": sugerido, "contexto": ctx})

print(f"\nVISIBLES: {len(hallazgos)}")
if hallazgos:
    from collections import defaultdict
    por_arch = defaultdict(list)
    for h in hallazgos:
        por_arch[h["archivo"]].append(h)
    for arch, hits in sorted(por_arch.items()):
        print(f"\n  {arch} ({len(hits)} hits)")
        for h in hits[:10]:
            print(f"    L{h['linea']:>4}  '{h['encontrado']}' -> '{h['sugerido']}'")
else:
    print("  (ninguno)")

print()
print("RESULTADO:", "LIMPIO" if len(hallazgos) == 0 else f"{len(hallazgos)} PENDIENTES")