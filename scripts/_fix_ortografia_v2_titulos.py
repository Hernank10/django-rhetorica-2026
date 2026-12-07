"""
_fix_ortografia_v2_titulos.py
Corrige Que/Como/Cual al inicio de titulos <h[1-6]> dentro de tarjetas.
Backup .bak, verificacion, manage.py check. Idempotente.
"""
import sys, re, shutil, subprocess
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime

print("=" * 78)
print("FASE 2: CORREGIR TITULOS Que/Como/Cual SIN TILDE")
print("=" * 78)

cwd = Path.cwd()
tpl_root = (cwd / "core" / "templates").resolve()

PATRONES_TITULO = [
    ("Que",    "Qué"),
    ("Como",   "Cómo"),
    ("Cual",   "Cuál"),
    ("Cuales", "Cuáles"),
    ("Donde",  "Dónde"),
    ("Cuando", "Cuándo"),
    ("Cuanto", "Cuánto"),
    ("Cuanta", "Cuánta"),
]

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
            if self._cap:
                self._flush()
            self._cap = True
            self._cid = tid
            self._start = self._pos
            self._depth = 1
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

    def handle_data(self, data):
        self._pos += len(data)

    def handle_entityref(self, name):
        self._pos += len(f"&{name};")

    def handle_charref(self, name):
        self._pos += len(f"&#{name};")

    def handle_comment(self, data):
        self._pos += len(f"<!--{data}-->")

    def _flush(self):
        self._cap = False
        self._depth = 0
        self._cid = None

def fix_titulo_inner(inner):
    """
    Corrige Que/Como/Cual al inicio del texto visible en inner.
    Devuelve (nuevo_inner, cambio) donde cambio = (word_original, word_fix, texto_visible).
    """
    # Texto visible (sin tags)
    text_only = re.sub(r"<[^>]+>", "", inner).strip()
    if not text_only:
        return inner, None

    for word, fix in PATRONES_TITULO:
        # Solo si el texto visible EMPIEZA con la palabra (case sensitive)
        if re.match(r"^" + re.escape(word) + r"\b", text_only):
            # Reemplazar SOLO la primera aparicion en el inner,
            # en el inicio del string o justo despues de un tag
            pat = re.compile(r"((?:\A|>)\s*)" + re.escape(word) + r"\b")
            new_inner, n = pat.subn(lambda m: m.group(1) + fix, inner, count=1)
            if n > 0:
                return new_inner, (word, fix, text_only[:80])
            break  # matched en texto pero no se pudo reemplazar
    return inner, None


def fix_titulos_en_bloque(bloque_html):
    """Corrige h1-h6 dentro del bloque HTML de una tarjeta. Devuelve (nuevo, cambios)."""
    cambios = []

    def repl(m):
        open_tag, inner, close_tag = m.group(1), m.group(2), m.group(3)
        new_inner, cambio = fix_titulo_inner(inner)
        if cambio:
            cambios.append(cambio)
            return open_tag + new_inner + close_tag
        return m.group(0)

    patron_h = re.compile(r"(<h[1-6][^>]*>)(.*?)(</h[1-6]>)", re.DOTALL)
    nuevo = patron_h.sub(repl, bloque_html)
    return nuevo, cambios


def procesar_archivo(tpl, rel):
    """Devuelve (src_original, src_nuevo, cambios)."""
    src = tpl.read_text(encoding="utf-8", errors="replace")
    if 'id="tarjeta-' not in src and "id='tarjeta-" not in src:
        return src, src, []

    p = Extractor()
    try:
        p.feed(src)
        p.close()
    except Exception as e:
        print(f"    [WARN] parser: {e}")
        return src, src, []

    nuevo = src
    todos_cambios = []
    # Procesar de derecha a izquierda para no desplazar offsets
    for cid, start, end in sorted(p.spans, key=lambda x: -x[1]):
        bloque = nuevo[start:end]
        bloque_fixed, cambios = fix_titulos_en_bloque(bloque)
        if cambios:
            nuevo = nuevo[:start] + bloque_fixed + nuevo[end:]
            todos_cambios.extend([(cid, c) for c in cambios])

    return src, nuevo, todos_cambios

print(f"\n[1] Backup y procesamiento")
backup_dir = cwd / "docs" / "backups" / datetime.now().strftime("%Y%m%d_%H%M%S")
backup_dir.mkdir(parents=True, exist_ok=True)
print(f"    Backups: {backup_dir}")

total_cambios = 0
archivos_tocados = []
archivos_sin_cambio = []

for f in sorted(tpl_root.rglob("*.html")):
    try:
        src0 = f.read_text(encoding="utf-8", errors="replace")
    except Exception:
        continue
    if 'id="tarjeta-' not in src0 and "id='tarjeta-" not in src0:
        continue

    rel = str(f.relative_to(tpl_root)).replace("\\", "/")
    src, nuevo, cambios = procesar_archivo(f, rel)

    if not cambios:
        archivos_sin_cambio.append(rel)
        continue

    # Backup
    bak = backup_dir / (f.name + ".bak")
    shutil.copy2(f, bak)

    # Escribir
    f.write_text(nuevo, encoding="utf-8")

    print(f"\n  [{rel}]  ({len(src)} -> {len(nuevo)} bytes)")
    for cid, (word, fix, texto) in cambios:
        print(f"    [{cid}]")
        print(f"      {word} -> {fix}")
        print(f"      titulo: {texto}")

    total_cambios += len(cambios)
    archivos_tocados.append((rel, len(cambios)))

print(f"\n[2] Resumen")
print(f"    Archivos tocados:    {len(archivos_tocados)}")
print(f"    Cambios de titulo:   {total_cambios}")
print(f"    Archivos sin cambio: {len(archivos_sin_cambio)}")

if not archivos_tocados:
    print(f"\n    [INFO] Nada que cambiar. Ya estaba corregido (idempotente).")
    sys.exit(0)

# ── Verificacion: re-auditar titulos ────────────────────────────
print(f"\n[3] Verificacion: titulos restantes sin tilde")
restantes = []
for f in sorted(tpl_root.rglob("*.html")):
    try:
        s = f.read_text(encoding="utf-8", errors="replace")
    except Exception:
        continue
    if 'id="tarjeta-' not in s and "id='tarjeta-" not in s:
        continue
    p = Extractor()
    p.feed(s); p.close()
    for cid, start, end in p.spans:
        bloque = s[start:end]
        for m in re.finditer(r"<h[1-6][^>]*>(.*?)</h[1-6]>", bloque, re.DOTALL):
            text_only = re.sub(r"<[^>]+>", "", m.group(1)).strip()
            for word, _fix in PATRONES_TITULO:
                if re.match(r"^" + re.escape(word) + r"\b", text_only):
                    rel = str(f.relative_to(tpl_root)).replace("\\", "/")
                    restantes.append((rel, cid, text_only[:60]))
                    break

if restantes:
    print(f"    [FAIL] Aun hay {len(restantes)} titulos sin tilde:")
    for rel, cid, t in restantes:
        print(f"      [{cid}] {rel}: {t}")
    sys.exit(1)
else:
    print(f"    [OK] 0 titulos sin tilde en todas las tarjetas")

# ── manage.py check ────────────────────────────────────────────
print(f"\n[4] manage.py check")
r = subprocess.run([sys.executable, "manage.py", "check"], capture_output=True, text=True)
if r.returncode != 0:
    print(f"    [FAIL]")
    print(r.stdout); print(r.stderr)
    sys.exit(1)
print(f"    [OK] pasa")

print()
print("=" * 78)
print(f"*** FASE 2 COMPLETADA: {total_cambios} TITULOS CORREGIDOS ***")
print("=" * 78)
print()
print("SIGUIENTE: revisar visualmente + git add/commit.")
print("Despues, FASE 3 (245 tildes en texto visible) cuando se pida.")