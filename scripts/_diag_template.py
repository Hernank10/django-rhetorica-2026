"""
_diag_template.py
Template de diagnostico de ortografia/redaccion para cualquier pagina Django.

Configura URL_OBJETIVO y ejecuta. Localiza el template por:
  1. resolve(URL) -> inspect.getsource -> busca render(request, "x.html")
  2. Fallback: busca por marcadores de contenido
  3. Fallback: busca por nombre de archivo

Solo lectura. Genera docs/AUDIT_<SLUG>.md
"""
import sys
import re
import html as html_mod
import inspect
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
from collections import Counter

# ══════════════════════════════════════════════════════════════════
# CONFIGURACION — cambia esto para auditar otra pagina
# ══════════════════════════════════════════════════════════════════
URL_OBJETIVO = "/lectura/guia-certificados/"
SLUG         = "guia-certificados"

# Marcadores de contenido (ordenados por especificidad, con y sin tilde)
MARCADORES = [
    "Guía para obtener certificados en django-rhetorica",
    "Guia para obtener certificados en django-rhetorica",
    "PILOT-",
    "certificado_verificacion",
    "Código de verificación único",
    "Codigo de verificacion unico",
]

# ══════════════════════════════════════════════════════════════════
print("=" * 78)
print(f"DIAGNOSTICO: {URL_OBJETIVO}")
print("=" * 78)

cwd = Path.cwd()
tpl_root = (cwd / "core" / "templates").resolve()

if not tpl_root.is_dir():
    print(f"[FAIL] No existe {tpl_root}")
    sys.exit(1)

# Asegurar Django
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django
django.setup()

# ══════════════════════════════════════════════════════════════════
# Diccionario completo (Fase 3 + 4a + guia-certificados)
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
}
DICC = {k: v for k, v in DICC.items() if k != v}

# Patrones de titulo Que/Como/Cual sin tilde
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
# LOCALIZADOR DE TEMPLATE (3 estrategias)
# ══════════════════════════════════════════════════════════════════
print(f"\n[1] Localizando template para {URL_OBJETIVO}...")

rel_main = None
src_main = None
size_main = 0
via = None

# Estrategia 1: resolve(URL) -> inspect -> render(...)
try:
    from django.urls import resolve
    match = resolve(URL_OBJETIVO)
    src_vista = inspect.getsource(match.func)

    renders = re.findall(
        r'render\s*\(\s*request\s*,\s*["\']([^"\']+)["\']',
        src_vista, re.DOTALL
    )
    if not renders:
        renders = re.findall(
            r'(?:TemplateResponse|render_to_string)\s*\(\s*(?:request\s*,\s*)?["\']([^"\']+)["\']',
            src_vista, re.DOTALL
        )

    for r in renders:
        for prefix in ["core/templates/", ""]:
            p = Path(prefix + r) if prefix else Path(r)
            if p.exists():
                rel_main = r
                src_main = p.read_text(encoding="utf-8", errors="replace")
                size_main = len(src_main)
                via = f"resolve('{URL_OBJETIVO}') -> render()"
                break
        if src_main: break

    print(f"    vista:      {match.func.__name__}")
    print(f"    url_name:   {match.url_name}")
    print(f"    namespace:  {match.namespace or '(vacio)'}")

except Exception as e:
    print(f"    [WARN] resolve fallo: {e}")

# Estrategia 2: buscar por marcadores de contenido
if not src_main:
    for marcador in MARCADORES:
        for f in tpl_root.rglob("*.html"):
            try:
                s = f.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue
            if marcador in s:
                rel_main = str(f.relative_to(tpl_root)).replace("\\", "/")
                src_main = s
                size_main = len(s)
                via = f"contenido '{marcador}'"
                break
        if src_main: break

# Estrategia 3: buscar por nombre de archivo
if not src_main:
    slug_norm = SLUG.replace("-", "_")
    for f in tpl_root.rglob("*.html"):
        if slug_norm in f.name.lower() or SLUG in f.name.lower():
            rel_main = str(f.relative_to(tpl_root)).replace("\\", "/")
            src_main = f.read_text(encoding="utf-8", errors="replace")
            size_main = len(src_main)
            via = f"filename ~ '{SLUG}'"
            break

if not src_main:
    print(f"\n[FAIL] No se pudo localizar el template por ninguna estrategia.")
    print(f"       Sugerencias:")
    print(f"       1. Verifica que {URL_OBJETIVO} responde 200")
    print(f"       2. Ejecuta: Get-ChildItem -Recurse core\\templates -Filter *.html | Select-String 'PILOT-'")
    print(f"       3. Anade el marcador exacto a MARCADORES[] al inicio del script")
    sys.exit(1)

print(f"\n    [OK] {rel_main}  ({size_main} bytes)")
print(f"         via: {via}")


# ══════════════════════════════════════════════════════════════════
# EXTRACTOR
# ══════════════════════════════════════════════════════════════════
class Extractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.cards = []
        self.h_titles = []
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
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6") and not self._cap:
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


# ══════════════════════════════════════════════════════════════════
# CHECKS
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
# EXTRACCION Y ANALISIS
# ══════════════════════════════════════════════════════════════════
print(f"\n[2] Extrayendo contenido...")
p = Extractor()
p.feed(src_main); p.close()

texto_visible = visible_text(src_main)
titulos = p.h_titles

print(f"    titulos h1-h6:    {len(titulos)}")
print(f"    palabras:         {len(texto_visible.split())}")
print(f"    tarjetas-*:       {len(p.cards)}")

alta = check_palabras(texto_visible)
media_titulos = []
for t in titulos:
    for cambio in check_titulo(t):
        media_titulos.append(cambio)
signos = check_signos(texto_visible)
baja = check_espacios(texto_visible)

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

# ── ALTA ────────────────────────────────────────────────────────
print(f"\n[4] ALTA — palabras sin tilde (por frecuencia)")
counter_alta = Counter()
for pal, corr, cnt, ctx in alta:
    counter_alta[(pal, corr)] += cnt
if counter_alta:
    for (mal, bien), n in counter_alta.most_common():
        print(f"    {n:>3}x  {mal:<20} -> {bien}")
else:
    print(f"    (ninguna)")

# ── MEDIA ───────────────────────────────────────────────────────
print(f"\n[5] MEDIA — titulos sin tilde")
if media_titulos:
    for mal, corr, titulo in media_titulos:
        print(f"    '{mal}' -> '{corr}'   en: {titulo[:70]}")
else:
    print(f"    (ninguno)")

# ── SIGNOS ──────────────────────────────────────────────────────
print(f"\n[6] SIGNOS — preguntas sin ¿")
if signos:
    for frag, fix in signos:
        print(f"    > {frag}")
else:
    print(f"    (ninguno)")

# ── BAJA ────────────────────────────────────────────────────────
print(f"\n[7] BAJA — espacios, ..., repetidas")
if baja:
    tipos = Counter(b[0] for b in baja)
    for t, n in tipos.most_common():
        print(f"    {t:<28} {n}")
    print(f"\n    Primeros 15:")
    for tipo, mal, bien, ctx in baja[:15]:
        print(f"      [{tipo}] {repr(mal)[:40]}")
        print(f"        ctx: ...{ctx[:90]}...")
else:
    print(f"    (ninguno)")

# ══════════════════════════════════════════════════════════════════
# REPORTE MARKDOWN
# ══════════════════════════════════════════════════════════════════
L = [
    f"# Auditoria: {SLUG}",
    "",
    f"**Generado:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
    f"**URL:** `{URL_OBJETIVO}`",
    f"**Template:** `{rel_main}`",
    f"**Via:** {via}",
    f"**Tamano:** {size_main} bytes · {len(texto_visible.split())} palabras · {len(titulos)} titulos",
    "",
    "---",
    "",
    "## 1. Resumen global",
    "",
    "| Severidad | Total |",
    "|---|---|",
    f"| ALTA | {n_alta} |",
    f"| MEDIA | {n_media} |",
    f"| SIGNOS | {n_signos} |",
    f"| BAJA | {n_baja} |",
    f"| **TOTAL** | **{total}** |",
    "",
    "---",
    "",
    "## 2. ALTA — palabras sin tilde",
    "",
    "| Mal | Correcto | Veces |",
    "|---|---|---|",
]
if counter_alta:
    for (mal, bien), n in counter_alta.most_common():
        L.append(f"| `{mal}` | `{bien}` | {n} |")
else:
    L.append("_(ninguna)_")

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
else:
    L.append("_(ninguno)_")

L += ["", "## 5. BAJA", ""]
if baja:
    for tipo, mal, bien, ctx in baja[:30]:
        L.append(f"- **{tipo}**: `{mal}`")
        L.append(f"  · ...{ctx[:100]}...")
else:
    L.append("_(ninguno)_")

OUT = cwd / "docs" / f"AUDIT_{SLUG.upper().replace('-', '_')}.md"
OUT.parent.mkdir(exist_ok=True)
OUT.write_text("\n".join(L), encoding="utf-8")
print(f"\n[8] Reporte: {OUT}")
print(f"           {OUT.stat().st_size} bytes, {len(L)} lineas")

# Dump de texto visible
DUMP = cwd / "docs" / f"AUDIT_{SLUG.upper().replace('-', '_')}_dump.txt"
DUMP.write_text(texto_visible, encoding="utf-8")
print(f"    Dump:    {DUMP}")
print(f"           {DUMP.stat().st_size} bytes")

print()
print("=" * 78)
print(f"*** {total} HALLAZGOS EN {rel_main} ***")
print("=" * 78)