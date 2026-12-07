"""
_audit_detallado_signos_baja.py
Muestra los SIGNOS y BAJA con contexto. Solo lectura.
"""
import sys, re, html as html_mod
from pathlib import Path
from html.parser import HTMLParser

print("=" * 78)
print("DETALLE: SIGNOS (6) y BAJA (75)")
print("=" * 78)

cwd = Path.cwd()
tpl_root = (cwd / "core" / "templates").resolve()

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
                self._cap = True; self._buf = [txt]; self._depth = 1; self._cid = tid
                return
            if self._cap: self._depth += 1; self._buf.append(txt); return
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

print(f"\n[1] Cargando tarjetas...")
inventario = []
for f in sorted(tpl_root.rglob("*.html")):
    try:
        src = f.read_text(encoding="utf-8", errors="replace")
    except Exception:
        continue
    if 'id="tarjeta-' not in src and "id='tarjeta-" not in src:
        continue
    p = Extractor()
    try:
        p.feed(src); p.close()
    except Exception:
        continue
    rel = str(f.relative_to(tpl_root)).replace("\\", "/")
    for cid, body in p.cards:
        inventario.append({
            "archivo": rel, "id": cid, "texto": visible_text(body),
        })
print(f"    {len(inventario)} tarjetas")

# ── SIGNOS ──────────────────────────────────────────────────────
print(f"\n[2] SIGNOS — preguntas con ? sin ¿")
signos_total = []
for c in inventario:
    for frag in re.split(r"(?<=[.!?])\s+", c["texto"]):
        if "?" in frag and "¿" not in frag and 5 < len(frag.strip()) < 200:
            signos_total.append((c["id"], c["archivo"], frag.strip()[:150]))
if not signos_total:
    print("    (ninguno)")
else:
    for cid, arch, frag in signos_total:
        print(f"\n    [{cid}]  ({arch})")
        print(f"      {frag}")

# ── BAJA ────────────────────────────────────────────────────────
print(f"\n[3] BAJA — espacios, ..., repeticiones")
baja_total = []
for c in inventario:
    txt = c["texto"]
    # espacios antes de puntuacion
    for m in re.finditer(r"\s+([,.;:!?])", txt):
        ctx = txt[max(0, m.start()-40):m.end()+20].strip()
        baja_total.append((c["id"], c["archivo"], "espacio", m.group(0), ctx))
    # ... vs …
    for m in re.finditer(r"\.\.\.", txt):
        ctx = txt[max(0, m.start()-40):m.end()+20].strip()
        baja_total.append((c["id"], c["archivo"], "tres_puntos", "...", ctx))
    # palabra repetida
    for m in re.finditer(r"\b(\w{3,})\s+\1\b", txt, re.IGNORECASE):
        ctx = txt[max(0, m.start()-40):m.end()+20].strip()
        baja_total.append((c["id"], c["archivo"], "repetida", m.group(0), ctx))

if not baja_total:
    print("    (ninguno)")
else:
    # Agrupar por tipo
    from collections import Counter
    tipos = Counter(b[2] for b in baja_total)
    print(f"    Total: {len(baja_total)}")
    print(f"    Por tipo:")
    for t, n in tipos.most_common():
        print(f"      {t:<15} {n}")

    print(f"\n    Detalle (primeros 40):")
    for cid, arch, tipo, mal, ctx in baja_total[:40]:
        print(f"\n    [{cid}] {tipo}")
        print(f"      mal: {repr(mal)[:60]}")
        print(f"      ctx: ...{ctx[:100]}...")
    if len(baja_total) > 40:
        print(f"\n    ... y {len(baja_total) - 40} mas")

print()
print("=" * 78)
print("*** SOLO LECTURA - Nada modificado ***")
print("=" * 78)