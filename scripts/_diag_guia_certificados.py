"""
_diag_guia_certificados.py
Diagnostico de ortografia y redaccion en la guia de certificados.
Solo lectura. Localiza el template por contenido unico.
Genera docs/AUDIT_GUIA_CERTIFICADOS.md
"""
import sys, re, html as html_mod
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
from collections import Counter

print("=" * 78)
print("DIAGNOSTICO: GUIA DE CERTIFICADOS")
print("=" * 78)

cwd = Path.cwd()
tpl_root = (cwd / "core" / "templates").resolve()

# Marcador unico de la pagina
MARCADOR = "Guia para obtener certificados en django-rhetorica"
MARCADOR_ALT = "Guia para obtener certificados"

# ── Diccionario extendido (Fase 3 + 4a + guia-certificados) ────
DICC = {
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
    "redaccion": "redacción",
    "retorica": "retórica", "retoricas": "retóricas",
    "retorico": "retórico", "retoricos": "retóricos",
    "linguisticas": "lingüísticas", "linguisticos": "lingüísticos",
    # Especificas de la guia de certificados
    "guia": "guía", "guias": "guías",
    "verificacion": "verificación", "verificaciones": "verificaciones",
    "descripcion": "descripción",
    "modulo": "módulo", "modulos": "módulos",
    "minimo": "mínimo", "minimos": "mínimos",
    "minima": "mínima", "minimas": "mínimas",
    "esta": "está",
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
    "boton": "botón", "botones": "botones",
    "digitos": "dígitos", "digito": "dígito",
    "emitio": "emitió",
    "tecnicos": "técnicos", "tecnicas": "técnicas",
    "solucion": "solución",
    "emision": "emisión",
    "grafico": "gráfico",
}
DICC = {k: v for k, v in DICC.items() if k != v}

# ── Patrones de titulo: Que/Como/Cual sin tilde ────────────────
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

# ── Localizar template ─────────────────────────────────────────
print(f"\n[1] Localizando template...")
candidatos = []
for f in sorted(tpl_root.rglob("*.html")):
    try:
        src = f.read_text(encoding="utf-8", errors="replace")
    except Exception:
        continue
    if MARCADOR in src or MARCADOR_ALT in src:
        rel = str(f.relative_to(tpl_root)).replace("\\", "/")
        candidatos.append((rel, len(src), src))

if not candidatos:
    print(f"    [FAIL] No se encontro ningun template con")
    print(f"           '{MARCADOR}'")
    print(f"           ni '{MARCADOR_ALT}'")
    sys.exit(1)

for rel, size, _ in candidatos:
    print(f"    [OK] {rel}  ({size} bytes)")

# Si hay varios, tomar el primero (normalmente es unico)
rel_main, size_main, src_main = candidatos[0]
print(f"\n    Template elegido: {rel_main}")


# ── Extractor de texto visible ─────────────────────────────────
class Extractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.cards = []  # tarjetas-*
        self.h_titles = []  # textos de h1-h6
        self._buf = []
        self._cap = False
        self._depth = 0
        self._cid = None
        self._in_h = None
    def handle_starttag(self, tag, attrs):
        txt = self.get_starttag_text() or f"<{tag}>"
        if tag == "div":
            tid = (dict(attrs).get("id") or "")
            if tid.startswith("tarjeta-"):
                if self._cap: self._flush()
                self._cap = True; self._buf = [txt]; self._depth = 1; self._cid = tid
                return
            if self._cap: self._depth += 1; self._buf.append(txt); return
        if self._cap: self._buf.append(txt)
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._in_h = tag
            self._buf = []
    def handle_startendtag(self, tag, attrs):
        if self._cap: self._buf.append(self.get_starttag_text() or f"<{tag}/>")
    def handle_endtag(self, tag):
        if self._cap:
            self._buf.append(f"</{tag}>")
            if tag == "div":
                self._depth -= 1
                if self._depth == 0: self._flush()
        if self._in_h == tag:
            title = re.sub(r"<[^>]+>", "", "".join(self._buf)).strip()
            if title:
                self.h_titles.append(title)
            self._in_h = None
            self._buf = []
    def handle_data(self, data):
        if self._cap or self._in_h:
            self._buf.append(data)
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


# ── Checks ─────────────────────────────────────────────────────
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
        if "?" in frag and "¿" not in frag and 5 < len(frag.strip()) < 200:
            s = frag.strip()
            out.append((s[:100], "¿" + s[:100]))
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

print(f"\n[2] Extrayendo contenido...")
p = Extractor()
p.feed(src_main); p.close()

texto_visible = visible_text(src_main)
titulos = p.h_titles

print(f"    titulos h1-h6:    {len(titulos)}")
print(f"    texto visible:    {len(texto_visible.split())} palabras")
print(f"    tarjetas-*:       {len(p.cards)}")

# ── Analisis ───────────────────────────────────────────────────
alta = check_palabras(texto_visible)

# MEDIA: titulos Que/Como/Cual + preguntas del FAQ que empiezan con "Si"
media_titulos = []
for t in titulos:
    for cambio in check_titulo(t):
        media_titulos.append(cambio)

# SIGNOS: preguntas sin ¿
signos = check_signos(texto_visible)

# BAJA
baja = check_espacios(texto_visible)

# ── Resumen global ─────────────────────────────────────────────
n_alta = sum(h[2] for h in alta)
n_media = len(media_titulos)
n_signos = len(signos)
n_baja = len(baja)
total = n_alta + n_media + n_signos + n_baja

print(f"\n[3] Resumen global")
print(f"    ALTA   (tildes):         {n_alta}")
print(f"    MEDIA  (titulos):        {n_media}")
print(f"    SIGNOS (falta ¿):        {n_signos}")
print(f"    BAJA   (espacios/...):   {n_baja}")
print(f"    TOTAL hallazgos:         {total}")

# ── Detalle ALTA ───────────────────────────────────────────────
print(f"\n[4] ALTA — palabras sin tilde (por frecuencia)")
counter_alta = Counter()
for pal, corr, cnt, ctx in alta:
    counter_alta[(pal, corr)] += cnt
for (mal, bien), n in counter_alta.most_common():
    print(f"    {n:>3}x  {mal:<20} -> {bien}")

# ── Detalle MEDIA ─────────────────────────────────────────────
if media_titulos:
    print(f"\n[5] MEDIA — titulos sin tilde")
    for mal, corr, titulo in media_titulos:
        print(f"    '{mal}' -> '{corr}'   en: {titulo[:70]}")
else:
    print(f"\n[5] MEDIA — 0 titulos sin tilde")

# ── Detalle SIGNOS ────────────────────────────────────────────
if signos:
    print(f"\n[6] SIGNOS — preguntas sin ¿")
    for frag, fix in signos:
        print(f"    > {frag}")
else:
    print(f"\n[6] SIGNOS — 0 preguntas sin ¿")

# ── Detalle BAJA ──────────────────────────────────────────────
if baja:
    print(f"\n[7] BAJA — {len(baja)} problemas")
    tipos = Counter(b[0] for b in baja)
    for t, n in tipos.most_common():
        print(f"    {t:<28} {n}")
    print(f"\n    Primeros 15:")
    for tipo, mal, bien, ctx in baja[:15]:
        print(f"      [{tipo}] {repr(mal)[:40]}")
        print(f"        ctx: ...{ctx[:80]}...")
else:
    print(f"\n[7] BAJA — 0 problemas")

# ── Reporte Markdown ──────────────────────────────────────────
L = [
    "# Auditoria: guia de certificados",
    "",
    f"**Generado:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
    f"**Template:** `{rel_main}`",
    f"**Tamano:** {size_main} bytes · {len(texto_visible.split())} palabras · {len(titulos)} titulos",
    "",
    "---",
    "",
    "## 1. Resumen global",
    "",
    "| Severidad | Total | Descripcion |",
    "|---|---|---|",
    f"| ALTA | {n_alta} | Palabras sin tilde |",
    f"| MEDIA | {n_media} | Titulos Que/Como/Cual sin tilde |",
    f"| SIGNOS | {n_signos} | Preguntas sin ¿ |",
    f"| BAJA | {n_baja} | Espacios, ..., repetidas |",
    f"| **TOTAL** | **{total}** | |",
    "",
    "---",
    "",
    "## 2. ALTA — palabras sin tilde",
    "",
    "| Mal | Correcto | Veces |",
    "|---|---|---|",
]
for (mal, bien), n in counter_alta.most_common():
    L.append(f"| `{mal}` | `{bien}` | {n} |")

L += ["", "## 3. MEDIA — titulos", ""]
if media_titulos:
    for mal, corr, titulo in media_titulos:
        L.append(f"- `{mal}` -> `{corr}`  ·  _{titulo[:80]}_")
else:
    L.append("_(ninguno)_")

L += ["", "## 4. SIGNOS — preguntas sin ¿", ""]
if signos:
    for frag, fix in signos:
        L.append(f"- `{frag}`")
        L.append(f"  -> `{fix}`")
else:
    L.append("_(ninguno)_")

L += ["", "## 5. BAJA", ""]
if baja:
    for tipo, mal, bien, ctx in baja[:30]:
        L.append(f"- **{tipo}**: `{mal}`")
        L.append(f"  · ...{ctx[:100]}...")
else:
    L.append("_(ninguno)_")

OUT = cwd / "docs" / "AUDIT_GUIA_CERTIFICADOS.md"
OUT.parent.mkdir(exist_ok=True)
OUT.write_text("\n".join(L), encoding="utf-8")
print(f"\n[8] Reporte: {OUT}")
print(f"           {OUT.stat().st_size} bytes, {len(L)} lineas")

print()
print("=" * 78)
print(f"*** {total} HALLAZGOS EN {rel_main} ***")
print("=" * 78)