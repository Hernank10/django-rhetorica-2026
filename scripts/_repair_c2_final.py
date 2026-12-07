import pathlib, re

path = pathlib.Path("scripts/_seed_textos_c2.py")
content = path.read_text(encoding="utf-8")

# ─── 1. LOCALIZAR MARCADORES ─────────────────────────────────
idx_wc_start = content.find('def wc(text):')
if idx_wc_start == -1:
    raise SystemExit("[ERROR] No se encontró 'def wc(text):'.")

idx_block6_start = content.find('    {\n        "titulo":', idx_wc_start)
if idx_block6_start == -1:
    raise SystemExit("[ERROR] No se encontró el inicio del bloque 6-10.")

marker_orphan = ']+\\b", text))'
idx_orphan = content.find(marker_orphan, idx_block6_start)
if idx_orphan == -1:
    raise SystemExit("[ERROR] No se encontró el fragmento huérfano.")

idx_header = content.find('def header(n, t):', idx_orphan)
if idx_header == -1:
    raise SystemExit("[ERROR] No se encontró 'def header(n, t):'.")

idx_nuevos_close = content.rfind(']', 0, idx_header)
if idx_nuevos_close == -1:
    raise SystemExit("[ERROR] No se encontró el ']' de cierre de NUEVOS.")

print(f"[INFO] wc() empieza en pos {idx_wc_start}")
print(f"[INFO] Bloque 6-10 empieza en pos {idx_block6_start}")
print(f"[INFO] Fragmento huérfano en pos {idx_orphan}")
print(f"[INFO] Cierre de NUEVOS en pos {idx_nuevos_close}")
print(f"[INFO] def header en pos {idx_header}")

# ─── 2. EXTRAER PARTES ───────────────────────────────────────
parte_a = content[:idx_wc_start]
print(f"[INFO] parte_a: {len(parte_a)} chars")

wc_fixed = (
    'def wc(text):\n'
    '    text = re.sub(r"<[^>]+>", " ", str(text or ""))\n'
    '    return len(re.findall(r"\\b[\\wáéíóúñÁÉÍÓÚÑü]+\\b", text))\n'
    '\n'
)
print(f"[INFO] wc_fixed: {len(wc_fixed)} chars")

bloque_6_10 = content[idx_block6_start:idx_orphan].rstrip()
print(f"[INFO] bloque_6_10: {len(bloque_6_10)} chars")

if bloque_6_10.rstrip().endswith(']'):
    bloque_6_10 = bloque_6_10.rstrip()[:-1].rstrip()
if not bloque_6_10.endswith('},'):
    raise SystemExit(f"[ERROR] bloque_6_10 no termina en '}},'. Ultimos 100: {bloque_6_10[-100:]!r}")

idx_nuevos_start = content.find('NUEVOS = [', idx_orphan)
if idx_nuevos_start == -1:
    raise SystemExit("[ERROR] No se encontró 'NUEVOS = [' después del huérfano.")

parte_b = content[idx_nuevos_start:idx_nuevos_close].rstrip()
print(f"[INFO] parte_b: {len(parte_b)} chars")
if not parte_b.endswith('},'):
    raise SystemExit(f"[ERROR] parte_b no termina en '}},'. Ultimos 100: {parte_b[-100:]!r}")

parte_c = content[idx_nuevos_close:]
print(f"[INFO] parte_c: {len(parte_c)} chars, empieza con: {parte_c[:60]!r}")

# ─── 3. RECONSTRUIR ──────────────────────────────────────────
nuevo_contenido = (
    parte_a
    + wc_fixed
    + parte_b
    + "\n"
    + bloque_6_10
    + "\n"
    + parte_c
)

# ─── 4. VERIFICACIONES ───────────────────────────────────────
titulos = [
    "La paradoja de la tolerancia",
    "El narrador no fiable en El Quijote",
    "El lenguaje como arma política",
    "La ética de la IA en decisiones médicas",
    "Carta a un joven escritor",
    "La ciudad como texto",
    "¿Progreso o barbarie? El debate sobre la Ilustración",
    "El problema de la conciencia en la filosofía de la mente",
    "La memoria como reconstrucción",
    "La traducción como traición",
]
all_ok = True
for t in titulos:
    count = nuevo_contenido.count(f'"titulo": "{t}"')
    if count != 1:
        all_ok = False
    print(f"  [{'OK ' if count == 1 else 'FAIL'}] ({count}x) {t}")

if not all_ok:
    raise SystemExit("[ERROR] Algun titulo no aparece exactamente una vez.")

wc_completo = 'return len(re.findall(r"\\b[\\wáéíóúñÁÉÍÓÚÑü]+\\b", text))'
if wc_completo not in nuevo_contenido:
    raise SystemExit("[ERROR] El wc() no quedo reconstruido.")

if re.search(r'^\s*\]\+\\b", text\)\)', nuevo_contenido, re.MULTILINE):
    raise SystemExit("[ERROR] Fragmento huérfano suelto detectado.")

if nuevo_contenido.count('NUEVOS = [') != 1:
    raise SystemExit("[ERROR] 'NUEVOS = [' no aparece exactamente una vez.")

if not re.search(r'\n\]\s*\n\s*def header', nuevo_contenido, re.MULTILINE):
    raise SystemExit("[ERROR] No hay ']' antes de 'def header'.")

print("[OK] Verificaciones pasadas.")
print(f"[OK] Longitud final: {len(nuevo_contenido)} chars, {nuevo_contenido.count(chr(10))} lineas.")

path.write_text(nuevo_contenido, encoding="utf-8")
print("[OK] Archivo reparado y escrito.")