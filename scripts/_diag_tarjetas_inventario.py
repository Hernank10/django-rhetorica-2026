"""
_diag_tarjetas_inventario.py
Solo lectura. Inventario de tarjetas contextuales en core/templates.
"""
import sys
import re
import html as html_mod
from pathlib import Path
from html.parser import HTMLParser

print("=" * 78)
print("INVENTARIO DE TARJETAS CONTEXTUALES")
print("=" * 78)

cwd = Path.cwd()
tpl_root = (cwd / "core" / "templates").resolve()

print(f"\n[0] Entorno")
print(f"    CWD:    {cwd}")
print(f"    Origen: {tpl_root}")
print(f"    Existe: {tpl_root.is_dir()}")
if not tpl_root.is_dir():
    print("[FAIL] No existe core/templates")
    sys.exit(1)

html_files = sorted(tpl_root.rglob("*.html"))
print(f"\n[1] Archivos .html: {len(html_files)}")

hits_literal = []
for f in html_files:
    try:
        src = f.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        print(f"    [ERROR] {f.name}: {e}")
        continue
    n_d = src.count('id="tarjeta-')
    n_s = src.count("id='tarjeta-")
    if n_d or n_s:
        rel = str(f.relative_to(tpl_root)).replace("\\", "/")
        hits_literal.append((rel, n_d + n_s, src))

print(f"\n[2] Archivos con id=tarjeta-: {len(hits_literal)}")
for rel, n, _ in hits_literal:
    print(f"    {n}  {rel}")

if not hits_literal:
    print("\n[FAIL] Ningun archivo contiene literalmente id=tarjeta-.")
    print("       Verifica manualmente:")
    print("       Get-Content core\\templates\\core\\corpus\\indice.html | Select-String 'tarjeta'")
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
                if self._cap:
                    self._flush()
                self._cap = True
                self._buf = [txt]
                self._depth = 1
                self._cid = tid
                return
            if self._cap:
                self._depth += 1
                self._buf.append(txt)
                return
        if self._cap:
            self._buf.append(txt)

    def handle_startendtag(self, tag, attrs):
        if self._cap:
            self._buf.append(self.get_starttag_text() or f"<{tag}/>")

    def handle_endtag(self, tag):
        if not self._cap:
            return
        self._buf.append(f"</{tag}>")
        if tag == "div":
            self._depth -= 1
            if self._depth == 0:
                self._flush()

    def handle_data(self, data):
        if self._cap:
            self._buf.append(data)

    def handle_comment(self, data):
        if self._cap:
            self._buf.append(f"<!--{data}-->")

    def _flush(self):
        if self._cap and self._cid:
            self.cards.append((self._cid, "".join(self._buf)))
        self._cap = False
        self._buf = []
        self._depth = 0
        self._cid = None


def visible_text(html_block):
    t = re.sub(r"<script[^>]*>.*?</script>", " ", html_block, flags=re.DOTALL)
    t = re.sub(r"<style[^>]*>.*?</style>", " ", t, flags=re.DOTALL)
    t = re.sub(r"<!--.*?-->", " ", t, flags=re.DOTALL)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html_mod.unescape(t)
    return re.sub(r"\s+", " ", t).strip()


def primer_titulo(html_block):
    for m in re.finditer(r"<h[1-6][^>]*>(.*?)</h[1-6]>", html_block, re.DOTALL):
        inner = re.sub(r"<[^>]+>", "", m.group(1))
        inner = html_mod.unescape(inner).strip()
        if inner:
            return inner[:80]
    return None


def urls_en(html_block):
    return sorted(set(re.findall(r"{%\s*url\s+['\"]([^'\"]+)['\"]", html_block)))

inventario = []
fallos = []

print(f"\n[3] Extrayendo tarjetas...")
for rel, n_lit, src in hits_literal:
    p = Extractor()
    try:
        p.feed(src)
        p.close()
    except Exception as e:
        fallos.append((rel, f"parser: {e}"))
        continue
    if len(p.cards) != n_lit:
        fallos.append((rel, f"literal={n_lit} extraidas={len(p.cards)}"))
    for cid, body in p.cards:
        txt = visible_text(body)
        inventario.append({
            "archivo": rel,
            "id": cid,
            "bytes": len(body),
            "palabras": len(txt.split()),
            "titulo": primer_titulo(body),
            "urls": urls_en(body),
            "texto": txt,
        })

print(f"    Extraidas: {len(inventario)}")
print(f"    Fallos:    {len(fallos)}")

print(f"\n[4] Detalle por tarjeta")
for i in inventario:
    print(f"\n    [{i['id']}]")
    print(f"      archivo:  {i['archivo']}")
    print(f"      tamano:   {i['bytes']} bytes / {i['palabras']} palabras")
    if i["titulo"]:
        print(f"      titulo:   {i['titulo']}")
    if i["urls"]:
        print(f"      urls:     {', '.join(i['urls'][:5])}")
    print(f"      preview:  {i['texto'][:120]}...")

if fallos:
    print(f"\n[5] Fallos")
    for rel, err in fallos:
        print(f"    [FAIL] {rel}: {err}")
else:
    print(f"\n[5] Sin fallos de extraccion")

dump = (cwd / "docs" / "INVENTARIO_TARJETAS_dump.txt")
dump.parent.mkdir(exist_ok=True)
with dump.open("w", encoding="utf-8") as fh:
    for i in inventario:
        fh.write(f"\n{'='*70}\n{i['archivo']}  ::  {i['id']}\n{'='*70}\n")
        fh.write(i["texto"])
        fh.write("\n")
print(f"\n[6] Dump: {dump} ({dump.stat().st_size} bytes)")

print()
print("=" * 78)
print(f"*** {len(inventario)} TARJETAS INVENTARIADAS ***")
print("=" * 78)