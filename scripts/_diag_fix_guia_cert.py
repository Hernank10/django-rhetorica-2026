"""
_diag_fix_guia_cert.py
Diagnostico + correccion de tildes/redaccion en /lectura/guia-certificados/.

El template es un shell: el texto real puede vivir en:
  - El template principal (poco probable)
  - Includes ({% include "..." %})
  - Strings literales en la vista (context dict, f-strings, HttpResponse)

Este script:
  1. Localiza todo lo anterior
  2. Extrae el texto RENDERIZADO via Client()
  3. Detecta problemas
  4. Traza cada problema al archivo fuente
  5. Con --apply: corrige en templates + strings del view (AST-verificado)

Uso:
  python scripts/_diag_fix_guia_cert.py                # diagnostico
  python scripts/_diag_fix_guia_cert.py --apply        # corregir templates
  python scripts/_diag_fix_guia_cert.py --apply --views  # + strings del view
"""
import sys
import re
import ast
import inspect
import shutil
import subprocess
import html as html_mod
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
from collections import Counter

# ══════════════════════════════════════════════════════════════════
# CONFIGURACION
# ══════════════════════════════════════════════════════════════════
URL_OBJETIVO = "/lectura/guia-certificados/"

DRY_RUN = "--apply" not in sys.argv
APPLY_VIEWS = "--views" in sys.argv

print("=" * 78)
print(f"GUIA DE CERTIFICADOS: diagnostico + fix")
print(f"URL: {URL_OBJETIVO}")
print(f"Modo: {'APLICAR' if not DRY_RUN else 'DRY-RUN'}"
      + (f" (+ views)" if APPLY_VIEWS else ""))
print("=" * 78)

cwd = Path.cwd()
tpl_root = (cwd / "core" / "templates").resolve()

# Django
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django
django.setup()

# ══════════════════════════════════════════════════════════════════
# DICCIONARIO: palabras sin tilde -> correctas
# Solo palabras NO ambiguas + las ambiguas marcadas
# ══════════════════════════════════════════════════════════════════
DICC = {
    # ── Acentos claros (siempre incorrecto sin tilde) ────────────
    "guia": "guía", "guias": "guías",
    "verificacion": "verificación", "verificaciones": "verificaciones",
    "codigo": "código", "codigos": "códigos",
    "unico": "único", "unica": "única", "unicos": "únicos", "unicas": "únicas",
    "modulo": "módulo", "modulos": "módulos",
    "descripcion": "descripción", "descripciones": "descripciones",
    "minimo": "mínimo", "minimos": "mínimos",
    "minima": "mínima", "minimas": "mínimas",
    "numero": "número", "numeros": "números",
    "certificacion": "certificación",
    "tecnico": "técnico", "tecnicos": "técnicos",
    "tecnica": "técnica", "tecnicas": "técnicas",
    "academico": "académico", "academica": "académica",
    "academicos": "académicos", "academicas": "académicas",
    "analisis": "análisis",
    "solucion": "solución", "soluciones": "soluciones",
    "informacion": "información", "informaciones": "informaciones",
    "anadir": "añadir", "anade": "añade", "anaden": "añaden",
    "emision": "emisión", "emitio": "emitió",
    "preve": "prevé",
    "boton": "botón", "botones": "botones",
    "digitos": "dígitos", "digito": "dígito",
    "tematicas": "temáticas", "tematico": "temático",
    "aplicacion": "aplicación", "aplicaciones": "aplicaciones",
    "funcion": "función",
    "sesion": "sesión",
    "leccion": "lección",
    "opcion": "opción",
    "version": "versión",
    "atencion": "atención",
    "grafico": "gráfico", "grafica": "gráfica",
    "graficos": "gráficos", "graficas": "gráficas",
    "estadistica": "estadística", "estadisticas": "estadísticas",
    "practica": "práctica", "practicas": "prácticas",
    "linguistico": "lingüístico", "linguistica": "lingüística",
    "parafrasis": "paráfrasis",
    "morfologia": "morfología",
    "ortografia": "ortografía",
    "evaluacion": "evaluación",
    "revision": "revisión",
    "catalogo": "catálogo",
    "redaccion": "redacción",
    "retorica": "retórica", "retoricas": "retóricas",
    "retorico": "retórico", "retoricos": "retóricos",
    "linguisticas": "lingüísticas", "linguisticos": "lingüísticos",
    "automatico": "automático", "automatica": "automática",
    "automaticos": "automáticos", "automaticas": "automáticas",
    "contrasena": "contraseña", "contrasenas": "contraseñas",
    "habra": "habrá", "habran": "habrán",
    "envio": "envío",
    "esta_dummy_skip": "esta_dummy_skip",  # placeholder

    # ── Adverbios y palabras con tilde diacrítica CLARA ─────────
    "tambien": "también",
    "asi": "así",
    "aqui": "aquí",
    "despues": "después",
    "ademas": "además",
    "quizas": "quizás",
    "solo": "solo",  # ya no lleva tilde segun RAE
    "rapido": "rápido", "rapida": "rápida",
    "rapidos": "rápidos", "rapidas": "rápidas",
    "facil": "fácil", "faciles": "fáciles",
    "dificil": "difícil", "dificiles": "difíciles",
    "basico": "básico", "basica": "básica",
    "basicos": "básicos", "basicas": "básicas",
    "tipico": "típico", "tipica": "típica",
    "logico": "lógico", "logica": "lógica",
    "espanol": "español", "espanola": "española",
    "ingles": "inglés", "frances": "francés", "aleman": "alemán",
    "linea": "línea", "lineas": "líneas",
    "pagina": "página", "paginas": "páginas",
    "seccion": "sección", "secciones": "secciones",
    "dia": "día", "dias": "días",
    "ultimo": "último", "ultima": "última",
    "ultimos": "últimos", "ultimas": "últimas",
    "manana": "mañana",
    "podras": "podrás", "podra": "podrá", "podran": "podrán",
    "tendra": "tendrá", "tendras": "tendrás",
    "sera": "será", "seras": "serás", "seran": "serán",
    "haria": "haría", "harian": "harían",
    "deberia": "debería", "deberian": "deberían",
    "podria": "podría", "podrian": "podrían",
    "estaran": "estarán",
    "estan": "están",
    "estas": "estás",  # ambiguo: determinante "estas" vs verbo "estás"
    "esta": "está",    # ambiguo: determinante "esta" vs verbo "está"
    "mas": "más",      # ambiguo: arcaico "mas" = pero (raro)
    "aun": "aún",      # ambiguo: "aun" = incluso vs "aún" = todavía
    "veras": "verás",  # ambiguo: "veras" = verdades vs "verás" = futuro
    "sabras": "sabrás",
    "querras": "querrás",
}
# Ambigüedades conocidas (para el reporte, no se aplican ciegamente)
AMBIGUAS = {"estas", "esta", "mas", "aun", "veras"}

DICC = {k: v for k, v in DICC.items() if k != v and k != "esta_dummy_skip"}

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


class TextExtractor(HTMLParser):
    """Extrae texto visible del HTML renderizado (sin tags, sin scripts)."""
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self._skip = None
        self._skip_depth = 0
        self._chunks = []
    def handle_starttag(self, tag, attrs):
        if self._skip is not None:
            if tag == self._skip:
                self._skip_depth += 1
            return
        if tag in RAW_TAGS:
            self._skip = tag
            self._skip_depth = 1
    def handle_endtag(self, tag):
        if self._skip is not None:
            if tag == self._skip:
                self._skip_depth -= 1
                if self._skip_depth == 0:
                    self._skip = None
            return
    def handle_data(self, data):
        if self._skip is None:
            self._chunks.append(data)
    def text(self):
        return re.sub(r"\s+", " ", "".join(self._chunks)).strip()


def visible_from_html(html):
    p = TextExtractor()
    p.feed(html); p.close()
    return html_mod.unescape(p.text())

# ══════════════════════════════════════════════════════════════════
# LOCALIZADOR: URL -> view -> template -> includes -> view strings
# ══════════════════════════════════════════════════════════════════
print(f"\n[1] Localizando todo lo relacionado con {URL_OBJETIVO}")

from django.urls import resolve
match = resolve(URL_OBJETIVO)
view_func = match.func
view_module = view_func.__module__
view_name = view_func.__name__

# Archivo del view
try:
    view_file = Path(inspect.getfile(view_func)).resolve()
except Exception as e:
    view_file = None
    print(f"    [WARN] No se pudo localizar el archivo del view: {e}")

print(f"    view:      {view_name}")
print(f"    modulo:    {view_module}")
if view_file:
    print(f"    archivo:   {view_file.relative_to(cwd)}")

# Template del render()
try:
    src_vista = inspect.getsource(view_func)
except Exception:
    src_vista = ""

renders = re.findall(
    r'render\s*\(\s*request\s*,\s*["\']([^"\']+)["\']',
    src_vista, re.DOTALL
)
if not renders:
    renders = re.findall(
        r'(?:TemplateResponse|render_to_string)\s*\(\s*(?:request\s*,\s*)?["\']([^"\']+)["\']',
        src_vista, re.DOTALL
    )

template_path = None
template_rel = None
for r in renders:
    for prefix in [tpl_root, cwd, Path("")]:
        p = (prefix / r) if prefix else Path(r)
        if p.exists():
            template_path = p
            template_rel = str(p.relative_to(tpl_root)).replace("\\", "/") if p.is_relative_to(tpl_root) else str(p)
            break
    if template_path:
        break

if not template_path:
    print(f"    [FAIL] No se pudo localizar el template (renders={renders})")
    sys.exit(1)

print(f"    template:  {template_rel}  ({template_path.stat().st_size} bytes)")


# ── Includes recursivos ────────────────────────────────────────
def find_includes(path, visited=None):
    """Devuelve [(path, src)] del template + todos sus includes."""
    if visited is None:
        visited = set()
    path = path.resolve()
    if path in visited:
        return []
    visited.add(path)
    try:
        src = path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return []
    result = [(path, src)]
    for m in re.finditer(r'{%\s*include\s+["\']([^"\']+)["\']', src):
        inc_rel = m.group(1)
        for base in [tpl_root, path.parent]:
            inc_path = (base / inc_rel) if base else Path(inc_rel)
            if inc_path.exists():
                result.extend(find_includes(inc_path, visited))
                break
    return result


all_templates = find_includes(template_path)
print(f"\n    templates relacionados: {len(all_templates)}")
for p, s in all_templates:
    try:
        rel = p.relative_to(tpl_root)
    except ValueError:
        rel = p
    print(f"      {rel}  ({len(s)} bytes)")


# ── String literals en el view source ──────────────────────────
def extract_string_literals(src, min_len=40):
    """Devuelve [(lineno, col, end_lineno, end_col, value, is_fstring)] de strings largos."""
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return []
    results = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            if len(node.value) >= min_len:
                results.append({
                    "lineno": node.lineno,
                    "col": node.col_offset,
                    "end_lineno": getattr(node, "end_lineno", node.lineno),
                    "end_col": getattr(node, "end_col_offset", node.col_offset + len(node.value)),
                    "value": node.value,
                    "is_fstring": False,
                })
        elif isinstance(node, ast.JoinedStr):
            for sub in ast.walk(node):
                if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                    if len(sub.value) >= min_len:
                        results.append({
                            "lineno": sub.lineno,
                            "col": sub.col_offset,
                            "end_lineno": getattr(sub, "end_lineno", sub.lineno),
                            "end_col": getattr(sub, "end_col_offset", sub.col_offset + len(sub.value)),
                            "value": sub.value,
                            "is_fstring": True,
                        })
    return results


view_strings = []
if view_file and view_file.exists():
    view_src = view_file.read_text(encoding="utf-8", errors="replace")
    view_strings = extract_string_literals(view_src)
    print(f"\n    strings largos en {view_file.name}: {len(view_strings)}")


# ── Fetch rendered via Client ──────────────────────────────────
print(f"\n[2] Renderizando {URL_OBJETIVO} via Client()")

from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()

test_user, _ = User.objects.get_or_create(
    username="audit_guia_cert",
    defaults={"is_active": True}
)
test_user.set_password("Audit!Temp123")
test_user.save()

client = Client()
client.login(username="audit_guia_cert", password="Audit!Temp123")

try:
    response = client.get(URL_OBJETIVO)
    if response.status_code != 200:
        print(f"    [FAIL] {URL_OBJETIVO} -> {response.status_code}")
        sys.exit(1)
    rendered_html = response.content.decode("utf-8", errors="replace")
    print(f"    [OK] status=200 · {len(rendered_html)} bytes HTML")
finally:
    test_user.delete()

# Texto visible del HTML renderizado
rendered_text = visible_from_html(rendered_html)
rendered_words = len(rendered_text.split())
print(f"    texto visible: {len(rendered_text)} chars · {rendered_words} palabras")

# ══════════════════════════════════════════════════════════════════
# ANALISIS del texto renderizado
# ══════════════════════════════════════════════════════════════════
print(f"\n[3] Analizando texto renderizado")

# ── ALTA: tildes ───────────────────────────────────────────────
alta = []
for pal, corr in DICC.items():
    pat = re.compile(r"\b" + re.escape(pal) + r"\b", re.IGNORECASE)
    matches = list(pat.finditer(rendered_text))
    if matches:
        for m in matches:
            ctx = rendered_text[max(0, m.start()-40):m.end()+40].strip()
            alta.append({
                "palabra": pal,
                "correcta": corr,
                "contexto": ctx,
                "ambigua": pal in AMBIGUAS,
                "pos": m.start(),
            })

# ── MEDIA: títulos Que/Como/Cual (raro aquí, pero por completitud) ──
media = []
for frag in re.finditer(r"<h[1-6][^>]*>(.*?)</h[1-6]>", rendered_html, re.DOTALL):
    title = re.sub(r"<[^>]+>", "", frag.group(1)).strip()
    for pat, fix in TITULO_PATTERNS:
        if re.match(pat, title):
            media.append({"actual": title, "fix": fix + title[3:]})
            break

# ── SIGNOS: preguntas sin ¿ ────────────────────────────────────
signos = []
for frag in re.split(r"(?<=[.!?])\s+", rendered_text):
    if "?" in frag and "¿" not in frag and 5 < len(frag.strip()) < 300:
        signos.append(frag.strip()[:150])

# ── Resumen ────────────────────────────────────────────────────
n_alta = len(alta)
n_alta_ambigua = sum(1 for h in alta if h["ambigua"])
n_alta_segura = n_alta - n_alta_ambigua
n_media = len(media)
n_signos = len(signos)

print(f"    ALTA   (tildes):              {n_alta}")
print(f"      - seguras (aplicables):     {n_alta_segura}")
print(f"      - ambiguas (revisar):       {n_alta_ambigua}")
print(f"    MEDIA  (titulos):             {n_media}")
print(f"    SIGNOS (falta ¿):             {n_signos}")

# ── Top palabras ───────────────────────────────────────────────
counter = Counter((h["palabra"], h["correcta"]) for h in alta)
print(f"\n    Top palabras:")
for (mal, bien), n in counter.most_common(20):
    tag = " [AMBIGUA]" if mal in AMBIGUAS else ""
    print(f"      {n:>3}x  {mal:<18} -> {bien}{tag}")


# ══════════════════════════════════════════════════════════════════
# TRAZAR CADA PROBLEMA A SU ARCHIVO FUENTE
# ══════════════════════════════════════════════════════════════════
print(f"\n[4] Localizando cada problema en fuentes")

# A) Buscar en templates
template_hits = {}  # palabra -> [(path, count)]
for p, src in all_templates:
    for pal in DICC:
        n = len(re.findall(r"\b" + re.escape(pal) + r"\b", src, re.IGNORECASE))
        if n > 0:
            try:
                rel = str(p.relative_to(tpl_root)).replace("\\", "/")
            except ValueError:
                rel = str(p)
            template_hits.setdefault(pal, []).append((rel, n))

# B) Buscar en view strings
view_hits = {}  # palabra -> [index_in_view_strings]
for pal in DICC:
    pat = re.compile(r"\b" + re.escape(pal) + r"\b", re.IGNORECASE)
    for idx, s in enumerate(view_strings):
        n = len(pat.findall(s["value"]))
        if n > 0:
            view_hits.setdefault(pal, []).append({
                "idx": idx,
                "lineno": s["lineno"],
                "count": n,
                "is_fstring": s["is_fstring"],
            })

# Resumen de localización
print(f"\n    Palabras en templates:")
if template_hits:
    for pal in sorted(template_hits):
        files = template_hits[pal]
        total = sum(n for _, n in files)
        print(f"      {pal:<18} x{total:<4} en:")
        for rel, n in files:
            print(f"        {rel}  (x{n})")
else:
    print(f"      (ninguna)")

print(f"\n    Palabras en view strings:")
if view_hits:
    for pal in sorted(view_hits):
        hits = view_hits[pal]
        print(f"      {pal:<18} en {len(hits)} string(s)")
        for h in hits[:3]:
            extra = " (f-string)" if h["is_fstring"] else ""
            print(f"        linea {h['lineno']}  x{h['count']}{extra}")
else:
    print(f"      (ninguna)")


# ══════════════════════════════════════════════════════════════════
# APLICAR FIX
# ══════════════════════════════════════════════════════════════════
def procesar_html(html):
    """Aplica DICC al texto visible de un bloque HTML (no a tags/atributos)."""
    out, changes, i, n = [], [], 0, len(html)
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
        text_block = html[i:j]
        # Aplicar diccionario
        def repl(m):
            orig = m.group(1)
            low = orig.lower()
            if low in AMBIGUAS:
                return orig  # no tocar ambiguas automaticamente
            corr = DICC[low]
            if orig[0].isupper():
                corr = corr[0].upper() + corr[1:]
            if orig != corr:
                changes.append((orig, corr))
            return corr
        pat = re.compile(
            r"\b(" + "|".join(sorted(DICC, key=len, reverse=True)) + r")\b",
            re.IGNORECASE,
        )
        new_text = pat.sub(repl, text_block)
        out.append(new_text)
        i = j
    return "".join(out), changes


def procesar_python_strings(src, min_len=40):
    """Aplica DICC a string literals (no f-strings) y reconstruye el source."""
    literals = extract_string_literals(src, min_len)
    # Procesar de atras hacia adelante para no descolocar posiciones
    literals_editados = 0
    total_changes = []
    src_lines = src.split("\n")

    for lit in sorted(literals, key=lambda x: (x["lineno"], x["col"]), reverse=True):
        if lit["is_fstring"]:
            continue  # no tocar f-strings

        # Aplicar diccionario al valor del string
        def repl(m):
            orig = m.group(1)
            low = orig.lower()
            if low in AMBIGUAS:
                return orig
            corr = DICC[low]
            if orig[0].isupper():
                corr = corr[0].upper() + corr[1:]
            if orig != corr:
                total_changes.append((orig, corr, lit["lineno"]))
            return corr

        pat = re.compile(
            r"\b(" + "|".join(sorted(DICC, key=len, reverse=True)) + r")\b",
            re.IGNORECASE,
        )
        new_value = pat.sub(repl, lit["value"])

        if new_value == lit["value"]:
            continue

        # Reemplazar en el source (solo si el valor original aparece literalmente)
        # Buscar el string entre comillas (simple o triple)
        original_escaped = lit["value"]
        if original_escaped in src:
            # Reemplazo textual simple (con cuidado de no romper sintaxis)
            # Buscamos el string con sus comillas alrededor
            for quote in ['"""', "'''", '"', "'"]:
                old = quote + original_escaped + quote
                new = quote + new_value + quote
                if old in src:
                    src = src.replace(old, new, 1)
                    literals_editados += 1
                    break

    return src, total_changes, literals_editados


print(f"\n[5] Aplicando fixes")

if DRY_RUN:
    print(f"    DRY-RUN: no se modifica nada.")
    print(f"    Se aplicarian:")
    print(f"      - {n_alta_segura} correcciones seguras en templates")
    print(f"      - {n_alta_ambigua} correcciones ambiguas (revisar manualmente)")
else:
    # Backup
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = cwd / "docs" / "backups" / f"guia_cert_{ts}"
    backup_dir.mkdir(parents=True, exist_ok=True)
    print(f"    Backups: {backup_dir}")

    # 1) Aplicar a templates
    templates_modificados = []
    total_tpl_changes = []
    for p, src_orig in all_templates:
        src_new, changes = procesar_html(src_orig)
        if not changes:
            continue
        # Backup
        try:
            rel = p.relative_to(tpl_root)
        except ValueError:
            rel = p.name
        bak = backup_dir / str(rel).replace("/", "_")
        bak.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, bak)
        # Escribir
        p.write_text(src_new, encoding="utf-8")
        templates_modificados.append((rel, len(changes)))
        total_tpl_changes.extend(changes)
        print(f"    [TPL] {rel}  {len(changes)} cambios")

    # 2) Aplicar a view strings (si --views)
    if APPLY_VIEWS and view_file:
        view_src_orig = view_file.read_text(encoding="utf-8", errors="replace")
        view_src_new, view_changes, n_lit = procesar_python_strings(view_src_orig)

        if n_lit > 0:
            # Verificar que el source sigue siendo Python valido
            try:
                ast.parse(view_src_new)
                valido = True
            except SyntaxError as e:
                valido = False
                print(f"    [FAIL] AST no parsea el source modificado: {e}")
                print(f"    [SKIP] No se modifica el view")

            if valido:
                bak_view = backup_dir / view_file.name
                shutil.copy2(view_file, bak_view)
                view_file.write_text(view_src_new, encoding="utf-8")
                print(f"    [VIEW] {view_file.name}  {len(view_changes)} cambios en {n_lit} string(s)")
                for orig, corr, lineno in view_changes[:10]:
                    print(f"      linea {lineno}: {orig} -> {corr}")
        else:
            print(f"    [VIEW] sin cambios")

    # manage.py check
    print(f"\n[6] manage.py check")
    r = subprocess.run(
        [sys.executable, "manage.py", "check"],
        capture_output=True, text=True
    )
    if r.returncode != 0:
        print(f"    [FAIL]")
        print(r.stdout); print(r.stderr)
        print(f"    Rollback: copia los .bak de {backup_dir}")
        sys.exit(1)
    print(f"    [OK] pasa")


# ══════════════════════════════════════════════════════════════════
# VERIFICAR re-renderizando
# ══════════════════════════════════════════════════════════════════
if not DRY_RUN:
    print(f"\n[7] Verificando re-renderizando...")

    # Reset Django para recargar templates modificados
    # (en la mayoria de casos no hace falta porque son archivos, no modulos python)
    if APPLY_VIEWS and view_file:
        import importlib
        try:
            mod = sys.modules.get(view_module)
            if mod:
                importlib.reload(mod)
        except Exception:
            pass

    test_user2, _ = User.objects.get_or_create(
        username="audit_guia_cert2",
        defaults={"is_active": True}
    )
    test_user2.set_password("Audit!Temp123")
    test_user2.save()

    client2 = Client()
    client2.login(username="audit_guia_cert2", password="Audit!Temp123")

    try:
        response2 = client2.get(URL_OBJETIVO)
        rendered2 = response2.content.decode("utf-8", errors="replace")
        text2 = visible_from_html(rendered2)

        # Detectar de nuevo
        alta2 = []
        for pal in DICC:
            pat = re.compile(r"\b" + re.escape(pal) + r"\b", re.IGNORECASE)
            matches = list(pat.finditer(text2))
            if matches and pal not in AMBIGUAS:
                alta2.append((pal, len(matches)))

        print(f"    status: {response2.status_code}")
        print(f"    palabras: {len(text2.split())}")
        if alta2:
            print(f"    [WARN] aun hay {sum(n for _, n in alta2)} tildes seguras pendientes:")
            for pal, n in alta2[:10]:
                print(f"      {pal}: {n}")
        else:
            print(f"    [OK] 0 tildes seguras pendientes")
    finally:
        test_user2.delete()


# ══════════════════════════════════════════════════════════════════
# REPORTE FINAL
# ══════════════════════════════════════════════════════════════════
print()
print("=" * 78)
if DRY_RUN:
    print(f"*** DRY-RUN: {n_alta_segura} tildes seguras + {n_alta_ambigua} ambiguas ***")
    print()
    print("Aplicar:")
    print(f"  python scripts\\_diag_fix_guia_cert.py --apply              (templates)")
    print(f"  python scripts\\_diag_fix_guia_cert.py --apply --views      (+ view strings)")
else:
    print(f"*** FIX APLICADO ***")
    print(f"  Tildes seguras aplicadas: {n_alta_segura}")
    print(f"  Ambiguas (no tocadas):    {n_alta_ambigua}")
    if view_file and APPLY_VIEWS:
        print(f"  View strings editados")
print("=" * 78)