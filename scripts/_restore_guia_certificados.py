"""
_restore_guia_certificados.py
Restaura 'tarjeta-guia-certificados' (eliminada en Fase 1) en los 5 archivos.
Lee del backup 20261106_174842, aplica tildes, inserta en el bloque panel.
DRY-RUN por defecto. --apply para escribir.
"""
import sys, re, shutil, subprocess
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime

print("=" * 78)
print("RESTAURAR 'tarjeta-guia-certificados' EN 5 ARCHIVOS")
print("=" * 78)

cwd = Path.cwd()
tpl_root = (cwd / "core" / "templates").resolve()
BACKUP_DIR = cwd / "docs" / "backups" / "20261106_174842"
DRY_RUN = "--apply" not in sys.argv
TARGET = "tarjeta-guia-certificados"

ARCHIVOS = [
    "core/estudiante/dashboard.html",
    "core/estudiante/mis_certificados.html",
    "core/estudiante/mis_cursos.html",
    "core/estudiante/mis_evaluaciones.html",
    "core/estudiante/mis_logros.html",
]

# Diccionario completo: Fase 3 + Fase 4a + específicas de certificados
DICC = {
    # Fase 3
    "catalogo": "catálogo", "catalogos": "catálogos",
    "tecnica": "técnica", "tecnicas": "técnicas",
    "metrica": "métrica", "metricas": "métricas",
    "estadistica": "estadística", "estadisticas": "estadísticas",
    "practica": "práctica", "practicas": "prácticas",
    "analisis": "análisis",
    "academico": "académico", "academica": "académica",
    "linguistico": "lingüístico", "linguistica": "lingüística",
    "parafrasis": "paráfrasis",
    "morfologia": "morfología",
    "ortografia": "ortografía",
    "evaluacion": "evaluación",
    "informacion": "información",
    "revision": "revisión",
    "grafica": "gráfica", "graficas": "gráficas",
    "grafico": "gráfico", "graficos": "gráficos",
    "basico": "básico", "basica": "básica",
    "basicos": "básicos", "basicas": "básicas",
    "tipico": "típico", "tipica": "típica",
    "logico": "lógico", "logica": "lógica",
    "rapido": "rápido", "rapida": "rápida",
    "facil": "fácil", "dificil": "difícil",
    "tambien": "también", "asi": "así", "aqui": "aquí",
    "despues": "después", "ademas": "además", "quizas": "quizás",
    "numero": "número", "numeros": "números",
    "codigo": "código", "codigos": "códigos",
    "unico": "único", "unica": "única",
    "dia": "día", "dias": "días",
    "ultimo": "último", "ultima": "última",
    "manana": "mañana",
    "espanol": "español", "ingles": "inglés", "frances": "francés",
    "aleman": "alemán",
    "linea": "línea", "lineas": "líneas",
    "pagina": "página", "paginas": "páginas",
    "seccion": "sección", "funcion": "función",
    "opcion": "opción", "sesion": "sesión",
    "version": "versión", "atencion": "atención",
    "accion": "acción", "leccion": "lección",
    "certificacion": "certificación",
    # Fase 4a
    "redaccion": "redacción",
    "retorica": "retórica", "retoricas": "retóricas",
    "retorico": "retórico", "retoricos": "retóricos",
    "linguisticas": "lingüísticas", "linguisticos": "lingüísticos",
    # Específicas de la guía de certificados
    "guia": "guía", "guias": "guías",
    "verificacion": "verificación",
    "mas": "más",
    "podras": "podrás", "podra": "podrá", "podran": "podrán",
}
DICC = {k: v for k, v in DICC.items() if k != v}

RAW_TAGS = {"script", "style", "code", "pre"}


class Extractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.spans = []
        self._cap = False
        self._depth = 0
        self._cid = None
        self._pos = 0
        self._start = 0
    def handle_starttag(self, tag, attrs):
        raw = self.get_starttag_text() or f"<{tag}>"
        tid = (dict(attrs).get("id") or "") if tag == "div" else ""
        if tag == "div" and tid.startswith("tarjeta-"):
            if self._cap: self._flush()
            self._cap = True; self._cid = tid; self._start = self._pos; self._depth = 1
        elif self._cap and tag == "div":
            self._depth += 1
        self._pos += len(raw)
    def handle_startendtag(self, tag, attrs):
        self._pos += len(self.get_starttag_text() or f"<{tag}/>")
    def handle_endtag(self, tag):
        self._pos += len(f"</{tag}>")
        if self._cap and tag == "div":
            self._depth -= 1
            if self._depth == 0:
                self.spans.append((self._cid, self._start, self._pos))
                self._flush()
    def handle_data(self, data): self._pos += len(data)
    def handle_entityref(self, name): self._pos += len(f"&{name};")
    def handle_charref(self, name): self._pos += len(f"&#{name};")
    def handle_comment(self, data): self._pos += len(f"<!--{data}-->")
    def _flush(self):
        self._cap = False; self._depth = 0; self._cid = None

def procesar_texto_visible(texto):
    cambios = []
    patron = re.compile(
        r"\b(" + "|".join(sorted(DICC, key=len, reverse=True)) + r")\b",
        re.IGNORECASE,
    )
    def repl(m):
        original = m.group(1)
        low = original.lower()
        correcta = DICC[low]
        if original[0].isupper():
            correcta = correcta[0].upper() + correcta[1:]
        if original != correcta:
            cambios.append((original, correcta))
        return correcta
    return patron.sub(repl, texto), cambios


def procesar_html(html):
    out, cambios, i, n = [], [], 0, len(html)
    while i < n:
        if html[i] == "<":
            j = html.find(">", i)
            if j == -1:
                out.append(html[i:]); break
            tag = html[i:j+1]
            out.append(tag)
            m = re.match(r"<\s*(\w+)", tag)
            if m and m.group(1).lower() in RAW_TAGS and not tag.rstrip().endswith("/>"):
                name = m.group(1).lower()
                close = f"</{name}>"
                k = html.lower().find(close, j + 1)
                if k == -1:
                    out.append(html[j+1:]); break
                out.append(html[j+1:k+len(close)])
                i = k + len(close); continue
            i = j + 1; continue
        j = html.find("<", i)
        if j == -1: j = n
        nuevo, cmb = procesar_texto_visible(html[i:j])
        out.append(nuevo)
        cambios.extend(cmb)
        i = j
    return "".join(out), cambios


def extraer_tarjeta(src, target_id):
    p = Extractor()
    p.feed(src); p.close()
    spans = [(cid, s, e) for cid, s, e in p.spans if cid == target_id]
    if not spans:
        return None
    cid, start, end = spans[0]
    return src[start:end]


def detectar_bloque(html):
    for b in ["panel", "content", "main", "contenido"]:
        if f"{{% block {b} %}}" in html:
            return b
    return None


def insertar_tarjeta(html, bloque, tarjeta):
    marker = f"{{% block {bloque} %}}"
    pos = html.find(marker)
    if pos == -1:
        return None
    pos_fin = pos + len(marker)
    antes = html[:pos_fin]
    despues = html[pos_fin:]
    if not antes.endswith("\n"):
        antes += "\n"
    if not despues.startswith("\n"):
        despues = "\n" + despues
    return antes + "\n" + tarjeta.strip() + "\n" + despues

print(f"\n[1] Modo: {'DRY-RUN (no escribe)' if DRY_RUN else 'APLICAR'}")
if not BACKUP_DIR.is_dir():
    print(f"[FAIL] No existe {BACKUP_DIR}")
    sys.exit(1)
print(f"    Backups origen: {BACKUP_DIR}")

resultados = []

for rel in ARCHIVOS:
    print(f"\n[{rel}]")
    bak = BACKUP_DIR / (Path(rel).name + ".bak")
    if not bak.exists():
        print(f"    [FAIL] No existe {bak.name}")
        resultados.append((rel, "NO_BAK", 0))
        continue

    src_bak = bak.read_text(encoding="utf-8", errors="replace")
    tarjeta_orig = extraer_tarjeta(src_bak, TARGET)
    if not tarjeta_orig:
        print(f"    [FAIL] No se encontro tarjeta en el backup")
        resultados.append((rel, "NO_TARJETA", 0))
        continue

    print(f"    tarjeta original: {len(tarjeta_orig)} bytes")

    tarjeta_fix, cambios = procesar_html(tarjeta_orig)
    print(f"    tildes aplicadas: {len(cambios)}")
    for (o, c) in cambios:
        print(f"      {o} -> {c}")

    if "lectura:guia_certificados" in tarjeta_fix:
        print(f"    [OK] enlace a lectura:guia_certificados presente")
    else:
        print(f"    [WARN] enlace a lectura:guia_certificados NO presente")

    tpl = tpl_root / rel
    if not tpl.exists():
        print(f"    [FAIL] No existe {tpl.name}")
        resultados.append((rel, "NO_HTML", 0))
        continue

    src = tpl.read_text(encoding="utf-8", errors="replace")

    if TARGET in src:
        print(f"    [SKIP] la tarjeta ya existe")
        resultados.append((rel, "SKIP", 0))
        continue

    bloque = detectar_bloque(src)
    if not bloque:
        print(f"    [FAIL] No se detecto bloque panel/content")
        resultados.append((rel, "NO_BLOQUE", 0))
        continue
    print(f"    bloque: '{bloque}'")

    nuevo = insertar_tarjeta(src, bloque, tarjeta_fix)
    if not nuevo:
        print(f"    [FAIL] Insercion fallo")
        resultados.append((rel, "FAIL", 0))
        continue

    print(f"    tamano: {len(src)} -> {len(nuevo)} bytes")

    if DRY_RUN:
        print(f"    --- BLOQUE RESULTANTE ---")
        for line in tarjeta_fix.strip().split("\n"):
            print(f"      {line}")
        print(f"    --- FIN BLOQUE ---")

    if not DRY_RUN:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        bak_actual = cwd / "docs" / "backups" / ts
        bak_actual.mkdir(parents=True, exist_ok=True)
        shutil.copy2(tpl, bak_actual / tpl.name)
        tpl.write_text(nuevo, encoding="utf-8")
        print(f"    [OK] restaurado (backup en {bak_actual})")

    resultados.append((rel, "OK", len(cambios)))

print(f"\n[2] Resumen")
for rel, estado, n in resultados:
    print(f"    [{estado:<12}] {rel}  ({n} tildes)")

if not DRY_RUN and any(r[1] == "OK" for r in resultados):
    print(f"\n[3] manage.py check")
    r = subprocess.run([sys.executable, "manage.py", "check"], capture_output=True, text=True)
    if r.returncode != 0:
        print(f"    [FAIL]")
        print(r.stdout); print(r.stderr)
        sys.exit(1)
    print(f"    [OK] pasa")

print()
if DRY_RUN:
    print(f"*** DRY-RUN: revisa el bloque arriba ***")
    print(f"    Aplicar: python scripts\\_restore_guia_certificados.py --apply")
else:
    print(f"*** RESTAURACION COMPLETADA ***")
    print(f"    SIGUIENTE: re-auditar con _audit_ortografia.py")