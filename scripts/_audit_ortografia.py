"""
_audit_ortografia.py
Auditoria de ortografia y redaccion en tarjetas contextuales.
Solo lectura. NO modifica archivos.
Genera docs/AUDIT_ORTOGRAFIA_v1.md
"""
import sys, re, html as html_mod
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
from collections import Counter, defaultdict

print("=" * 78)
print("AUDITORIA ORTOGRAFIA Y REDACCION - TARJETAS")
print("=" * 78)

cwd = Path.cwd()
tpl_root = (cwd / "core" / "templates").resolve()
if not tpl_root.is_dir():
    print(f"[FAIL] No existe {tpl_root}")
    sys.exit(1)

class Extractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.cards = []
        self._buf = []
        self._cap = False
        self._depth = 0
        self._cid = None
    def handle_starttag(self, tag, attrs):
        txt = self.get_starttag_text() or f"<{tag}>"
        if tag == "div":
            tid = (dict(attrs).get("id") or "")
            if tid.startswith("tarjeta-"):
                if self._cap: self._flush()
                self._cap = True
                self._buf = [txt]
                self._depth = 1
                self._cid = tid
                return
            if self._cap:
                self._depth += 1
                self._buf.append(txt)
                return
        if self._cap: self._buf.append(txt)
    def handle_startendtag(self, tag, attrs):
        if self._cap: self._buf.append(self.get_starttag_text() or f"<{tag}/>")
    def handle_endtag(self, tag):
        if not self._cap: return
        self._buf.append(f"</{tag}>")
        if tag == "div":
            self._depth -= 1
            if self._depth == 0: self._flush()
    def handle_data(self, data):
        if self._cap: self._buf.append(data)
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

def primer_titulo(h):
    for m in re.finditer(r"<h[1-6][^>]*>(.*?)</h[1-6]>", h, re.DOTALL):
        inner = html_mod.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
        if inner: return inner
    return None

inventario = []
for f in sorted(tpl_root.rglob("*.html")):
    try:
        src = f.read_text(encoding="utf-8", errors="replace")
    except Exception:
        continue
    if src.count('id="tarjeta-') + src.count("id='tarjeta-") == 0:
        continue
    p = Extractor()
    try:
        p.feed(src); p.close()
    except Exception as e:
        print(f"  [WARN] {f.name}: {e}")
        continue
    rel = str(f.relative_to(tpl_root)).replace("\\", "/")
    for cid, body in p.cards:
        inventario.append({
            "archivo": rel,
            "id": cid,
            "html": body,
            "texto": visible_text(body),
            "titulo": primer_titulo(body),
        })

print(f"\n[1] Tarjetas: {len(inventario)}")
ids = Counter(c["id"] for c in inventario)
dups = {k: v for k, v in ids.items() if v > 1}
print(f"    IDs duplicados: {len(dups)}")

# ── Diccionario: palabra sin tilde -> forma correcta ────────────────
PALABRAS_ALTA = {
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
    "certificaciones": "certificaciones",  # plural correcto, no deberia estar
}
# quitar entradas donde el plural es igual (no son error)
PALABRAS_ALTA = {k: v for k, v in PALABRAS_ALTA.items() if k != v}

# ── Patrones de titulo: Que/Como/Cual sin tilde ─────────────────────
TITULO_PATTERNS = [
    (r"^Que\s+",      "Qué "),
    (r"^Como\s+",     "Cómo "),
    (r"^Cual\s+",     "Cuál "),
    (r"^Cuales\s+",   "Cuáles "),
    (r"^Donde\s+",    "Dónde "),
    (r"^Cuando\s+",   "Cuándo "),
    (r"^Cuanto\s+",   "Cuánto "),
    (r"^Cuanta\s+",   "Cuánta "),
]

# ── Funciones de check ─────────────────────────────────────────────
def check_palabras(texto):
    """Devuelve [(palabra, correcta, count, contexto)]."""
    out = []
    for pal, corr in PALABRAS_ALTA.items():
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
    """Preguntas con ? sin ¿ al inicio del fragmento."""
    out = []
    for frag in re.split(r"(?<=[.!?])\s+", texto):
        if "?" in frag and "¿" not in frag and 5 < len(frag.strip()) < 200:
            s = frag.strip()
            out.append((s[:100], "¿" + s[:100]))
    return out

def check_espacios(texto):
    """Espacio antes de puntuacion, ... vs …, repeticiones."""
    out = []
    for m in re.finditer(r"\s+([,.;:!?])", texto):
        if m.group(1) == "?" and "¿" in texto[max(0,m.start()-50):m.end()]:
            continue
        ctx = texto[max(0, m.start()-30):m.end()+30].strip()
        out.append(("espacio antes de puntuacion", m.group(0), m.group(1), ctx))
    for m in re.finditer(r"\.\.\.", texto):
        ctx = texto[max(0, m.start()-30):m.end()+30].strip()
        out.append(("tres puntos", "...", "…", ctx))
    for m in re.finditer(r"\b(\w{3,})\s+\1\b", texto, re.IGNORECASE):
        ctx = texto[max(0, m.start()-30):m.end()+30].strip()
        out.append(("palabra repetida", m.group(0), "", ctx))
    return out

# ── Analisis ───────────────────────────────────────────────────────
for c in inventario:
    c["alta"]    = check_palabras(c["texto"])
    c["media"]   = check_titulo(c["titulo"])
    c["signos"]  = check_signos(c["texto"])
    c["baja"]    = check_espacios(c["texto"])
    c["n_alta"]   = sum(h[2] for h in c["alta"])
    c["n_media"]  = len(c["media"])
    c["n_signos"] = len(c["signos"])
    c["n_baja"]   = len(c["baja"])
    c["total"]    = c["n_alta"] + c["n_media"] + c["n_signos"] + c["n_baja"]

con_hallazgos = [c for c in inventario if c["total"] > 0]
limpios       = [c for c in inventario if c["total"] == 0]

tot_alta   = sum(c["n_alta"]   for c in inventario)
tot_media  = sum(c["n_media"]  for c in inventario)
tot_signos = sum(c["n_signos"] for c in inventario)
tot_baja   = sum(c["n_baja"]   for c in inventario)

print(f"\n[2] Resumen global")
print(f"    Tarjetas totales:       {len(inventario)}")
print(f"    Con hallazgos:          {len(con_hallazgos)}")
print(f"    Limpias:                {len(limpios)}")
print(f"    ---")
print(f"    ALTA   (tildes):        {tot_alta}")
print(f"    MEDIA  (Que/Como/Cual): {tot_media}")
print(f"    SIGNOS (falta ¿):       {tot_signos}")
print(f"    BAJA   (espacios/...):  {tot_baja}")
print(f"    TOTAL hallazgos:        {tot_alta+tot_media+tot_signos+tot_baja}")

# ── Duplicados ─────────────────────────────────────────────────────
print(f"\n[3] IDs duplicados:")
for cid, n in sorted(dups.items(), key=lambda x: -x[1]):
    archivos = [c["archivo"] for c in inventario if c["id"] == cid]
    print(f"    [{n}x] {cid}")
    for a in archivos:
        print(f"          - {a}")

# ── Top palabras ALTA ─────────────────────────────────────────────
counter_alta = Counter()
for c in inventario:
    for pal, corr, cnt, _ in c["alta"]:
        counter_alta[(pal, corr)] += cnt

print(f"\n[4] Top 15 palabras sin tilde:")
for (mal, bien), n in counter_alta.most_common(15):
    print(f"    {n:>4}x  {mal:<20} -> {bien}")

# ── Detalle por tarjeta (solo las que tienen hallazgos) ───────────
print(f"\n[5] Detalle por tarjeta con hallazgos:")
for c in sorted(con_hallazgos, key=lambda x: -x["total"]):
    print(f"\n    [{c['id']}]  total={c['total']}")
    print(f"      archivo: {c['archivo']}")
    if c["titulo"]:
        print(f"      titulo:  {c['titulo']}")
    for pal, corr, cnt, ctx in c["alta"]:
        print(f"      ALTA  {pal} -> {corr}  (x{cnt})")
    for mal, corr, titulo in c["media"]:
        print(f"      MEDIA titulo empieza con '{mal}' -> '{corr}'")
    if c["signos"]:
        print(f"      SIGNOS {len(c['signos'])} pregunta(s) sin ¿")
    if c["baja"]:
        print(f"      BAJA  {len(c['baja'])} problema(s) menor")

# ── Reporte Markdown ──────────────────────────────────────────────
L = [
    "# Auditoria de ortografia y redaccion - Tarjetas contextuales",
    "",
    f"**Generado:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
    f"**Tarjetas totales:** {len(inventario)}",
    f"**Con hallazgos:** {len(con_hallazgos)}  ·  **Limpias:** {len(limpios)}",
    "",
    "## 1. Resumen global",
    "",
    "| Severidad | Total | Descripcion |",
    "|---|---|---|",
    f"| ALTA | {tot_alta} | Palabras sin tilde (catalogo, tecnica, etc.) |",
    f"| MEDIA | {tot_media} | Titulos con Que/Como/Cual sin tilde |",
    f"| SIGNOS | {tot_signos} | Preguntas sin ¿ |",
    f"| BAJA | {tot_baja} | Espacios, ..., palabras repetidas |",
    f"| **TOTAL** | **{tot_alta+tot_media+tot_signos+tot_baja}** | |",
    "",
    "## 2. IDs duplicados",
    "",
]
if dups:
    L.append("| ID | Veces | Archivos |")
    L.append("|---|---|---|")
    for cid, n in sorted(dups.items(), key=lambda x: -x[1]):
        archivos = [c["archivo"] for c in inventario if c["id"] == cid]
        L.append(f"| `{cid}` | {n} | " + "<br>".join(f"`{a}`" for a in archivos) + " |")
else:
    L.append("_(ninguno)_")

L += ["", "## 3. Top palabras sin tilde", "", "| Mal | Correcto | Veces |", "|---|---|---|"]
for (mal, bien), n in counter_alta.most_common(30):
    L.append(f"| `{mal}` | `{bien}` | {n} |")

L += ["", "## 4. Detalle por tarjeta", ""]
for c in sorted(con_hallazgos, key=lambda x: -x["total"]):
    L.append(f"### `{c['id']}`  ({c['total']} hallazgos)")
    L.append("")
    L.append(f"- **Archivo:** `{c['archivo']}`")
    if c["titulo"]:
        L.append(f"- **Titulo:** {c['titulo']}")
    L.append("")
    if c["alta"]:
        L.append("**ALTA (palabras sin tilde):**")
        L.append("")
        for pal, corr, cnt, ctx in c["alta"]:
            ctx_esc = ctx.replace("|", "\\|")[:80]
            L.append(f"- `{pal}` -> `{corr}` (x{cnt})  · _{ctx_esc}_")
        L.append("")
    if c["media"]:
        L.append("**MEDIA (titulo):**")
        L.append("")
        for mal, corr, titulo in c["media"]:
            L.append(f"- Empieza con `{mal}` -> deberia ser `{corr}`")
        L.append("")
    if c["signos"]:
        L.append("**SIGNOS (falta ¿):**")
        L.append("")
        for frag, fix in c["signos"][:10]:
            L.append(f"- `{frag}` -> `{fix}`")
        L.append("")
    if c["baja"]:
        L.append("**BAJA:**")
        L.append("")
        for tipo, mal, bien, ctx in c["baja"][:15]:
            L.append(f"- {tipo}: `{mal}`")
        L.append("")

L += ["## 5. Tarjetas limpias", ""]
for c in limpios:
    L.append(f"- `{c['id']}`  ({c['archivo']})")

OUT = cwd / "docs" / "AUDIT_ORTOGRAFIA_v1.md"
OUT.parent.mkdir(exist_ok=True)
OUT.write_text("\n".join(L), encoding="utf-8")

print(f"\n[6] Reporte: {OUT}")
print(f"           {OUT.stat().st_size} bytes, {len(L)} lineas")
print()
print("=" * 78)
print(f"*** {tot_alta+tot_media+tot_signos+tot_baja} HALLAZGOS EN {len(con_hallazgos)} TARJETAS ***")
print("=" * 78)