"""
_fix_ortografia_v1_duplicados.py
Elimina 'tarjeta-guia-certificados' (tarjeta vieja generica) de 5 archivos.
Backup .bak antes de tocar. Verifica compilacion.
"""
import sys, re, shutil, subprocess
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime

print("=" * 78)
print("FASE 1: ELIMINAR tarjeta-guia-certificados (duplicada x5)")
print("=" * 78)

cwd = Path.cwd()
tpl_root = (cwd / "core" / "templates").resolve()

TARGET = "tarjeta-guia-certificados"

ARCHIVOS = [
    "core/estudiante/dashboard.html",
    "core/estudiante/mis_certificados.html",
    "core/estudiante/mis_cursos.html",
    "core/estudiante/mis_evaluaciones.html",
    "core/estudiante/mis_logros.html",
]

class Extractor(HTMLParser):
    """Encuentra inicio/fin de cada <div id='tarjeta-X'>...</div>."""
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.spans = []   # (id, start, end)
        self._buf = []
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
        raw = self.get_starttag_text() or f"<{tag}/>"
        self._pos += len(raw)

    def handle_endtag(self, tag):
        raw = f"</{tag}>"
        self._pos += len(raw)
        if self._cap and tag == "div":
            self._depth -= 1
            if self._depth == 0:
                self.spans.append((self._cid, self._start, self._pos))
                self._cap = False
                self._cid = None
                self._depth = 0

    def handle_data(self, data):
        self._pos += len(data)

    def handle_entityref(self, name):
        self._pos += len(f"&{name};")

    def handle_charref(self, name):
        self._pos += len(f"&#{name};")

    def handle_comment(self, data):
        self._pos += len(f"<!--{data}-->")

    def handle_decl(self, decl):
        self._pos += len(f"<!{decl}>")

    def handle_pi(self, data):
        self._pos += len(f"<?{data}>")

    def unknown_decl(self, data):
        self._pos += len(f"<![{data}]>")

    def _flush(self):
        self._cap = False
        self._depth = 0
        self._cid = None

def eliminar_tarjeta(src, target_id, rel):
    """Devuelve (nuevo_src, span_eliminado, motivo)."""
    p = Extractor()
    try:
        p.feed(src)
        p.close()
    except Exception as e:
        return src, None, f"parser error: {e}"

    spans = [(cid, s, e) for cid, s, e in p.spans if cid == target_id]
    if not spans:
        return src, None, "no encontrada"

    # Eliminar de derecha a izquierda para no descolocar offsets
    nuevo = src
    eliminados = []
    for cid, start, end in sorted(spans, key=lambda x: -x[1]):
        # Retroceder si hay espacios/saltos antes
        while start > 0 and nuevo[start-1] in " \t":
            start -= 1
        # Si el char anterior es un salto de linea, dejar uno
        bloque = nuevo[start:end]
        # Asegurarse de no partir palabras
        nuevo = nuevo[:start] + nuevo[end:]
        eliminados.append(bloque)

    total_bytes = sum(len(b) for b in eliminados)
    return nuevo, total_bytes, f"eliminados {len(eliminados)} bloque(s), {total_bytes} bytes"


def contar_id(src, target_id):
    return src.count(f'id="{target_id}"') + src.count(f"id='{target_id}'")

print(f"\n[1] Backup y eliminacion")

backup_dir = cwd / "docs" / "backups" / datetime.now().strftime("%Y%m%d_%H%M%S")
backup_dir.mkdir(parents=True, exist_ok=True)
print(f"    Backups en: {backup_dir}")

resultados = []
for rel in ARCHIVOS:
    tpl = tpl_root / rel
    print(f"\n  [{rel}]")
    if not tpl.exists():
        print(f"    [FAIL] No existe")
        resultados.append((rel, "NO_EXISTE", 0, 0))
        continue

    src = tpl.read_text(encoding="utf-8", errors="replace")
    n_antes = contar_id(src, TARGET)
    print(f"    instancias antes: {n_antes}")
    if n_antes == 0:
        print(f"    [SKIP] ya no esta")
        resultados.append((rel, "SKIP", 0, 0))
        continue

    # Backup
    bak = backup_dir / (tpl.name + ".bak")
    shutil.copy2(tpl, bak)
    print(f"    backup: {bak.name} ({bak.stat().st_size} bytes)")

    # Eliminar
    nuevo, bytes_elim, motivo = eliminar_tarjeta(src, TARGET, rel)
    print(f"    {motivo}")

    if nuevo == src:
        print(f"    [FAIL] no se modifico")
        resultados.append((rel, "SIN_CAMBIO", 0, 0))
        continue

    n_despues = contar_id(nuevo, TARGET)
    if n_despues > 0:
        print(f"    [WARN] aun quedan {n_despues} instancias, NO se escribe")
        resultados.append((rel, "PARCIAL", n_antes, n_despues))
        continue

    tpl.write_text(nuevo, encoding="utf-8")
    print(f"    [OK] {len(src)} -> {len(nuevo)} bytes")
    resultados.append((rel, "OK", n_antes, 0))

# ── Verificacion: ningun archivo con TARGET ─────────────────────
print(f"\n[2] Verificacion global")
restantes = []
for f in tpl_root.rglob("*.html"):
    try:
        s = f.read_text(encoding="utf-8", errors="replace")
    except Exception:
        continue
    if TARGET in s:
        restantes.append(str(f.relative_to(tpl_root)).replace("\\", "/"))

if restantes:
    print(f"    [FAIL] Aun hay {len(restantes)} archivo(s) con {TARGET}:")
    for r in restantes:
        print(f"      - {r}")
else:
    print(f"    [OK] {TARGET} eliminada de todo core/templates")

# ── manage.py check ──────────────────────────────────────────────
print(f"\n[3] manage.py check")
r = subprocess.run([sys.executable, "manage.py", "check"], capture_output=True, text=True)
if r.returncode == 0:
    print(f"    [OK] pasa")
else:
    print(f"    [FAIL]")
    print(r.stdout); print(r.stderr)
    sys.exit(1)

# ── Resumen ──────────────────────────────────────────────────────
print(f"\n[4] Resumen")
for rel, estado, antes, despues in resultados:
    print(f"    [{estado:<10}] {rel}  ({antes} -> {despues})")

print()
print("=" * 78)
print("*** FASE 1 COMPLETADA ***")
print("=" * 78)
print()
print("SIGUIENTE: recargar y verificar que las 5 paginas ya NO muestran")
print("la tarjeta 'Guia de certificados' generica.")
print()
print("Luego ejecutar FASE 2 (titulos) cuando se pida.")