"""
_audit_global.py
Auditoria de ortografia/redaccion en TODOS los templates Django.
Solo lectura. Genera docs/AUDIT_GLOBAL.md + dumps por archivo.

Uso:
  python scripts/_audit_global.py                    # todo
  python scripts/_audit_global.py --only certificad  # filtro por substring
  python scripts/_audit_global.py --top 30           # top N con mas hallazgos
"""
import sys
import re
import html as html_mod
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
from collections import Counter, defaultdict

# ══════════════════════════════════════════════════════════════════
print("=" * 78)
print("AUDITORIA GLOBAL — TODOS LOS TEMPLATES")
print("=" * 78)

cwd = Path.cwd()
tpl_root = (cwd / "core" / "templates").resolve()

if not tpl_root.is_dir():
    print(f"[FAIL] No existe {tpl_root}")
    sys.exit(1)

# Flags CLI
ONLY = None
TOP  = None
for i, arg in enumerate(sys.argv):
    if arg == "--only" and i + 1 < len(sys.argv):
        ONLY = sys.argv[i + 1].lower()
    if arg == "--top" and i + 1 < len(sys.argv):
        try:
            TOP = int(sys.argv[i + 1])
        except ValueError:
            pass

if ONLY:
    print(f"    Filtro: solo archivos con '{ONLY}' en el path")
if TOP:
    print(f"    Top:    {TOP} archivos con mas hallazgos")

# ══════════════════════════════════════════════════════════════════
# Diccionario completo (Fase 3 + 4a + guia-certificados + generales)
# ══════════════════════════════════════════════════════════════════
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
    # Guia certificados
    "guia": "guía", "guias": "guías",
    "verificacion": "verificación",
    "descripcion": "descripción",
    "modulo": "módulo", "modulos": "módulos",
    "minimo": "mínimo", "minimos": "mínimos",
    "minima": "mínima", "minimas": "mínimas",
    "mas": "más",
    "anadir": "añadir", "anade": "añade",
    "preve": "prevé",
    "automatico": "automático", "automaticos": "automáticos",
    "automatica": "automática", "automaticas": "automáticas",
    "contrasena": "contraseña",
    "habra": "habrá",
    "tematicas": "temáticas", "tematico": "temático",
    "veras": "verás",
    "aun": "aún",
    "envio": "envío",
    "boton": "botón",
    "digitos": "dígitos", "digito": "dígito",
    "emitio": "emitió",
    "tecnicos": "técnicos",
    "solucion": "solución",
    "emision": "emisión",
    "podras": "podrás", "podra": "podrá", "podran": "podrán",
    "estan": "están", "estas": "estás",
    "servira": "servirá", "podria": "podría",
    "sera": "será", "seran": "serán", "seria": "sería",
    "serias": "serías", "serian": "serían",
    "tendra": "tendrá", "tendras": "tendrás",
    "haria": "haría", "harian": "harían",
    "deberia": "debería", "deberian": "deberían",
    "podriamos": "podríamos",
    "tambien": "también",
    "practicamente": "prácticamente",
    "unicamente": "únicamente",
    "rapidamente": "rápidamente",
    "facilmente": "fácilmente",
    "dificilmente": "difícilmente",
}
DICC = {k: v for k, v in DICC.items() if k != v}

TITULO_PATTERNS = [
    (r"^Que\s+",    "Qué "),
    (r"^Como\s+",   "Cómo "),
    (r"^Cual\s+",   "Cuál "),
    (r"^Cuales\s+", "Cuáles "),
    (r"^Donde\s+",  "Dónde "),
    (r"^Cuando\s+", "Cuándo "),
    (r"^Cuanto\s+", "Cuánto "),
    (r"^Cuanta\s+", "Cuánta "),
]

RAW_TAGS = {"script", "style", "code", "pre"}

# ══════════════════════════════════════════════════════════════════
# EXTRACTOR UNIVERSAL
# Captura texto visible de: tarjetas-*, cualquier h1-h6, y texto suelto
# ══════════════════════════════════════════════════════════════════
class PageExtractor(HTMLParser):
    """
    Extrae:
      - cards:  [(id, html_bloque)]   de <div id="tarjeta-*">
      - titulos: [texto]              de <h1>..<h6>
      - texto_suelto: str              de todo el texto visible (sin tags)
    """
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.cards = []
        self.titulos = []
        self._buf = []
        self._cap = False
        self._depth = 0
        self._cid = None
        self._in_h = None
        self._h_buf = []
        self._skip_depth = 0
        self._skip_tag = None
        self._texto_chunks = []

    def handle_starttag(self, tag, attrs):
        txt = self.get_starttag_text() or f"<{tag}>"

        # Skip RAW tags (script/style/code/pre)
        if self._skip_tag is not None:
            if tag == self._skip_tag:
                self._skip_depth += 1
            return
        if tag in RAW_TAGS:
            self._skip_tag = tag
            self._skip_depth = 1
            return

        # Captura de tarjetas
        if tag == "div":
            tid = (dict(attrs).get("id") or "")
            if tid.startswith("tarjeta-"):
                if self._cap: self._flush()
                self._cap = True; self._buf = [txt]; self._depth = 1; self._cid = tid
                return
            if self._cap: self._depth += 1; self._buf.append(txt); return

        if self._cap: self._buf.append(txt)

        # Captura de titulos
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6") and not self._in_h:
            self._in_h = tag
            self._h_buf = []

    def handle_startendtag(self, tag, attrs):
        if self._skip_tag is not None:
            return
        if self._cap: self._buf.append(self.get_starttag_text() or f"<{tag}/>")

    def handle_endtag(self, tag):
        if self._skip_tag is not None:
            if tag == self._skip_tag:
                self._skip_depth -= 1
                if self._skip_depth == 0:
                    self._skip_tag = None
            return

        if self._cap:
            self._buf.append(f"</{tag}>")
            if tag == "div":
                self._depth -= 1
                if self._depth == 0: self._flush()

        if self._in_h == tag:
            title = re.sub(r"<[^>]+>", "", "".join(self._h_buf)).strip()
            if title:
                self.titulos.append(title)
            self._in_h = None
            self._h_buf = []

    def handle_data(self, data):
        if self._skip_tag is not None:
            return
        if self._cap: self._buf.append(data)
        if self._in_h: self._h_buf.append(data)
        self._texto_chunks.append(data)

    def handle_comment(self, data):
        if self._cap: self._buf.append(f"<!--{data}-->")

    def _flush(self):
        if self._cap and self._cid:
            self.cards.append((self._cid, "".join(self._buf)))
        self._cap = False; self._buf = []; self._depth = 0; self._cid = None


def visible_text(h):
    t = re.sub(r"<script[^>]*>.*?</script>", " ", h, flags=re.DOTALL)
    t = re.sub(r"<style[^>]*>.*?</style>", " ", t, flags=re.DOTALL)
    t = re.sub(r"<!--.*?-->", " ", t, flags=re.DOTALL)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html_mod.unescape(t)
    return re.sub(r"\s+", " ", t).strip()


# ══════════════════════════════════════════════════════════════════
# CHECKS (idénticos a los de las fases previas)
# ══════════════════════════════════════════════════════════════════
def check_palabras(texto):
    out = []
    for pal, corr in DICC.items():
        pat = re.compile(r"\b" + re.escape(pal) + r"\b", re.IGNORECASE)
        matches = list(pat.finditer(texto))
        if matches:
            m = matches[0]
            ctx = texto[max(0, m.start()-40):m.end()+40].strip()
            out.append((pal, corr, len(matches), ctx))
    return out


def check_titulo(titulo):
    if not titulo: return []
    out = []
    for pat, fix in TITULO_PATTERNS:
        m = re.match(pat, titulo)
        if m:
            out.append((m.group(0).strip(), fix.strip(), titulo))
    return out


def check_signos(texto):
    out = []
    for frag in re.split(r"(?<=[.!?])\s+", texto):
        if "?" in frag and "¿" not in frag and 5 < len(frag.strip()) < 300:
            s = frag.strip()
            out.append((s[:120], "¿" + s[:120]))
    return out


def check_espacios(texto):
    out = []
    for m in re.finditer(r"\s+([,.;:!?])", texto):
        ctx = texto[max(0, m.start()-30):m.end()+30].strip()
        out.append(("espacio antes de puntuacion", m.group(0), m.group(1), ctx))
    for m in re.finditer(r"\.\.\.", texto):
        ctx = texto[max(0, m.start()-30):m.end()+30].strip()
        out.append(("tres puntos", "...", "…", ctx))
    for m in re.finditer(r"\b(\w{3,})\s+\1\b", texto, re.IGNORECASE):
        ctx = texto[max(0, m.start()-30):m.end()+30].strip()
        out.append(("palabra repetida", m.group(0), "", ctx))
    return out


# ══════════════════════════════════════════════════════════════════
# AUDITORIA POR ARCHIVO
# ══════════════════════════════════════════════════════════════════
def auditar_archivo(f):
    src = f.read_text(encoding="utf-8", errors="replace")
    rel = str(f.relative_to(tpl_root)).replace("\\", "/")

    p = PageExtractor()
    try:
        p.feed(src); p.close()
    except Exception as e:
        return None, f"parser: {e}"

    # Texto visible: reconstruido desde los chunks (sin scripts/styles)
    texto_visible = re.sub(r"\s+", " ", "".join(p._texto_chunks)).strip()
    texto_visible = html_mod.unescape(texto_visible)

    # ── ALTA ──
    alta = check_palabras(texto_visible)

    # ── MEDIA (solo titulos) ──
    media = []
    for t in p.titulos:
        for cambio in check_titulo(t):
            media.append(cambio)

    # ── SIGNOS ──
    signos = check_signos(texto_visible)

    # ── BAJA ──
    baja = check_espacios(texto_visible)

    return {
        "archivo":        rel,
        "bytes":          len(src),
        "palabras":       len(texto_visible.split()),
        "n_titulos":      len(p.titulos),
        "n_tarjetas":     len(p.cards),
        "tarjetas_ids":   [cid for cid, _ in p.cards],
        "alta":           alta,
        "media":          media,
        "signos":         signos,
        "baja":           baja,
        "n_alta":         sum(h[2] for h in alta),
        "n_media":        len(media),
        "n_signos":       len(signos),
        "n_baja":         len(baja),
        "texto":          texto_visible,
    }, None

# ══════════════════════════════════════════════════════════════════
# EJECUCION
# ══════════════════════════════════════════════════════════════════
print(f"\n[1] Escaneando templates...")
todos_html = sorted(tpl_root.rglob("*.html"))
print(f"    .html encontrados: {len(todos_html)}")

if ONLY:
    todos_html = [f for f in todos_html if ONLY in str(f).lower()]
    print(f"    tras filtro '{ONLY}': {len(todos_html)}")

resultados = []
fallos = []

for f in todos_html:
    try:
        r, err = auditar_archivo(f)
        if err:
            fallos.append((str(f.relative_to(tpl_root)), err))
            continue
        if r:
            resultados.append(r)
    except Exception as e:
        fallos.append((str(f.relative_to(tpl_root)), str(e)))

# Calcular totales por archivo
for r in resultados:
    r["total"] = r["n_alta"] + r["n_media"] + r["n_signos"] + r["n_baja"]

# ── Totales globales ───────────────────────────────────────────
tot_alta   = sum(r["n_alta"]   for r in resultados)
tot_media  = sum(r["n_media"]  for r in resultados)
tot_signos = sum(r["n_signos"] for r in resultados)
tot_baja   = sum(r["n_baja"]   for r in resultados)
tot_total  = tot_alta + tot_media + tot_signos + tot_baja

con_hallazgos = [r for r in resultados if r["total"] > 0]
limpios       = [r for r in resultados if r["total"] == 0]

print(f"\n[2] Resumen global")
print(f"    Archivos auditados:      {len(resultados)}")
print(f"    Con hallazgos:           {len(con_hallazgos)}")
print(f"    Limpios:                 {len(limpios)}")
print(f"    ---")
print(f"    ALTA   (tildes):         {tot_alta}")
print(f"    MEDIA  (titulos):        {tot_media}")
print(f"    SIGNOS (falta ¿):        {tot_signos}")
print(f"    BAJA   (espacios/...):   {tot_baja}")
print(f"    TOTAL hallazgos:         {tot_total}")

if fallos:
    print(f"\n    Fallos:                  {len(fallos)}")
    for rel, err in fallos[:5]:
        print(f"      [FAIL] {rel}: {err}")
    if len(fallos) > 5:
        print(f"      ... y {len(fallos)-5} mas")

# ── Tabla maestra ordenada por total ───────────────────────────
print(f"\n[3] Tabla maestra (ordenada por total DESC)")

filas_mostrar = sorted(con_hallazgos, key=lambda x: -x["total"])
if TOP:
    filas_mostrar = filas_mostrar[:TOP]
    print(f"    (Top {TOP})")

print(f"\n    {'#':>3}  {'ALTA':>4}  {'MED':>3}  {'SIG':>3}  {'BAJ':>3}  {'TOT':>3}  {'ARCHIVO'}")
print(f"    {'---':>3}  {'----':>4}  {'---':>3}  {'---':>3}  {'---':>3}  {'---':>3}  {'-'*45}")
for i, r in enumerate(filas_mostrar, 1):
    print(f"    {i:>3}  {r['n_alta']:>4}  {r['n_media']:>3}  "
          f"{r['n_signos']:>3}  {r['n_baja']:>3}  {r['total']:>3}  {r['archivo']}")

# ── Top palabras ALTA global ──────────────────────────────────
counter_global = Counter()
for r in resultados:
    for pal, corr, cnt, _ in r["alta"]:
        counter_global[(pal, corr)] += cnt

print(f"\n[4] Top 20 palabras sin tilde (global)")
if counter_global:
    for (mal, bien), n in counter_global.most_common(20):
        print(f"    {n:>4}x  {mal:<20} -> {bien}")
else:
    print(f"    (ninguna)")

# ── Top titulos MEDIA global ──────────────────────────────────
todos_media = []
for r in resultados:
    for mal, corr, titulo in r["media"]:
        todos_media.append((r["archivo"], mal, corr, titulo))
print(f"\n[5] Titulos sin tilde (MEDIA)")
if todos_media:
    for arch, mal, corr, titulo in todos_media[:20]:
        print(f"    '{mal}' -> '{corr}'  en {arch}")
        print(f"      {titulo[:75]}")
else:
    print(f"    (ninguno)")

# ══════════════════════════════════════════════════════════════════
# REPORTE MARKDOWN MAESTRO
# ══════════════════════════════════════════════════════════════════
L = [
    "# Auditoria global — ortografia y redaccion",
    "",
    f"**Generado:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
    f"**Archivos auditados:** {len(resultados)}",
    f"**Con hallazgos:** {len(con_hallazgos)}  ·  **Limpios:** {len(limpios)}",
    "",
    "---",
    "",
    "## 1. Resumen global",
    "",
    "| Severidad | Total |",
    "|---|---|",
    f"| ALTA (tildes) | {tot_alta} |",
    f"| MEDIA (titulos) | {tot_media} |",
    f"| SIGNOS (falta ¿) | {tot_signos} |",
    f"| BAJA (espacios/...) | {tot_baja} |",
    f"| **TOTAL** | **{tot_total}** |",
    "",
    "---",
    "",
    "## 2. Tabla por archivo (ordenada por total DESC)",
    "",
    "| # | ALTA | MEDIA | SIGNOS | BAJA | TOTAL | Archivo |",
    "|---|---|---|---|---|---|---|",
]
for i, r in enumerate(sorted(con_hallazgos, key=lambda x: -x["total"]), 1):
    L.append(f"| {i} | {r['n_alta']} | {r['n_media']} | {r['n_signos']} | "
             f"{r['n_baja']} | **{r['total']}** | `{r['archivo']}` |")

L += ["", "---", "", "## 3. Top palabras sin tilde (ALTA)", "",
      "| Mal | Correcto | Veces |", "|---|---|---|"]
for (mal, bien), n in counter_global.most_common(30):
    L.append(f"| `{mal}` | `{bien}` | {n} |")

L += ["", "---", "", "## 4. Titulos sin tilde (MEDIA)", ""]
if todos_media:
    for arch, mal, corr, titulo in todos_media:
        L.append(f"- **{arch}**")
        L.append(f"  - `{mal}` -> `{corr}`")
        L.append(f"  - _{titulo[:90]}_")
else:
    L.append("_(ninguno)_")

L += ["", "---", "", "## 5. Archivos limpios", ""]
for r in limpios:
    L.append(f"- `{r['archivo']}`  ({r['palabras']} palabras)")

L += ["", "---", "", "## 6. Detalle por archivo con hallazgos", ""]
for r in sorted(con_hallazgos, key=lambda x: -x["total"]):
    L.append(f"### `{r['archivo']}` — {r['total']} hallazgos")
    L.append("")
    L.append(f"- {r['bytes']} bytes · {r['palabras']} palabras · "
             f"{r['n_titulos']} titulos · {r['n_tarjetas']} tarjetas")
    if r["tarjetas_ids"]:
        L.append(f"- Tarjetas: {', '.join('`'+t+'`' for t in r['tarjetas_ids'])}")
    L.append("")

    if r["alta"]:
        L.append("**ALTA:**")
        for pal, corr, cnt, ctx in r["alta"]:
            L.append(f"- `{pal}` -> `{corr}` (x{cnt})")
        L.append("")

    if r["media"]:
        L.append("**MEDIA (titulos):**")
        for mal, corr, titulo in r["media"]:
            L.append(f"- `{mal}` -> `{corr}`  ·  _{titulo[:80]}_")
        L.append("")

    if r["signos"]:
        L.append("**SIGNOS:**")
        for frag, fix in r["signos"][:10]:
            L.append(f"- `{frag}`")
        if len(r["signos"]) > 10:
            L.append(f"- _... y {len(r['signos'])-10} mas_")
        L.append("")

    if r["baja"]:
        L.append(f"**BAJA:** {len(r['baja'])}")
        L.append("")

OUT = cwd / "docs" / "AUDIT_GLOBAL.md"
OUT.parent.mkdir(exist_ok=True)
OUT.write_text("\n".join(L), encoding="utf-8")
print(f"\n[6] Reporte maestro: {OUT}")
print(f"           {OUT.stat().st_size} bytes, {len(L)} lineas")

# ── Dumps individuales ─────────────────────────────────────────
DUMP_DIR = cwd / "docs" / "audit_dumps"
DUMP_DIR.mkdir(parents=True, exist_ok=True)

dumps_creados = 0
for r in sorted(con_hallazgos, key=lambda x: -x["total"]):
    slug = r["archivo"].replace("/", "__").replace(".html", "")
    dump = DUMP_DIR / f"{slug}.txt"
    with dump.open("w", encoding="utf-8") as fh:
        fh.write(f"=== {r['archivo']} ===\n")
        fh.write(f"palabras: {r['palabras']}\n")
        fh.write(f"ALTA: {r['n_alta']}  MEDIA: {r['n_media']}  "
                 f"SIGNOS: {r['n_signos']}  BAJA: {r['n_baja']}\n\n")
        fh.write(r["texto"])
    dumps_creados += 1

print(f"    Dumps:          {DUMP_DIR}/  ({dumps_creados} archivos)")

print()
print("=" * 78)
print(f"*** {tot_total} HALLAZGOS EN {len(con_hallazgos)}/{len(resultados)} ARCHIVOS ***")
print("=" * 78)
print()
print("Reportes generados:")
print(f"  {OUT.relative_to(cwd)}")
print(f"  {DUMP_DIR.relative_to(cwd)}/  ({dumps_creados} dumps .txt)")