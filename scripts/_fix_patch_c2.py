import pathlib, re

path = pathlib.Path("scripts/_seed_textos_c2.py")
content = path.read_text(encoding="utf-8")

# 1. Localizar el bloque mal insertado: desde '"titulo": "La ciudad como texto"' hasta el cierre ']' que precede a 'def header'
# Patrón: texto que empieza con el primer texto 6 y termina con el último cierre de dict + ]
start_marker = '    {\n        "titulo": "La ciudad como texto",'
idx_start = content.find(start_marker)
if idx_start == -1:
    raise SystemExit("[ERROR] No se encontró el bloque de textos 6-10 mal insertado.")

# El final del bloque es el último ']' antes de 'def header'
idx_header = content.find("def header(n, t):", idx_start)
if idx_header == -1:
    raise SystemExit("[ERROR] No se encontró 'def header' después del bloque.")

# El bloque 6-10 termina en el ']' inmediatamente anterior a 'def header' (ignorando whitespace)
segment = content[idx_start:idx_header]
last_bracket = segment.rfind(']')
if last_bracket == -1:
    raise SystemExit("[ERROR] No se encontró el ']' de cierre del bloque 6-10.")
idx_end = idx_start + last_bracket + 1  # +1 para incluir el ']'

bloque_6_10 = content[idx_start:idx_end]
print(f"[INFO] Bloque 6-10 detectado: {len(bloque_6_10)} chars")

# 2. Eliminar el bloque del lugar equivocado
content_sin_bloque = content[:idx_start] + content[idx_end:]

# 3. Ahora buscar el ']' de cierre de NUEVOS en el contenido limpio
#    El cierre de NUEVOS es el ']' que está justo antes de '\n\ndef header'
pattern = re.compile(r'\n\]\s*\n\s*\ndef header', re.MULTILINE)
match = pattern.search(content_sin_bloque)
if not match:
    raise SystemExit("[ERROR] No se encontró el ']\\n\\ndef header' de cierre de NUEVOS.")

# Posición del ']' que cierra NUEVOS (está dentro del match, primer ']')
idx_close_original = content_sin_bloque.rfind(']', 0, match.start() + len(match.group(0)))
if idx_close_original == -1:
    raise SystemExit("[ERROR] No se encontró el ']' de cierre de NUEVOS.")

print(f"[INFO] Cierre de NUEVOS en posición {idx_close_original}")

# 4. Insertar el bloque 6-10 JUSTO ANTES del ']' de cierre de NUEVOS
#    El bloque 6-10 incluye su propio ']' al final, así que lo insertamos sin ese ']'
#    para no duplicar. Mejor: insertamos el bloque tal cual (con ']') y borramos el ']' original.
#    Estrategia más limpia: insertar el bloque SIN su ']' final, y dejar el ']' original cerrar NUEVOS.
if not bloque_6_10.rstrip().endswith(']'):
    raise SystemExit("[ERROR] El bloque 6-10 no termina en ']'. Revisar.")

# Quitar el ']' final del bloque (con posible whitespace alrededor)
bloque_sin_cierre = bloque_6_10.rstrip()[:-1].rstrip()
if not bloque_sin_cierre.endswith('},'):
    raise SystemExit("[ERROR] El bloque 6-10 no termina en '},'. Revisar.")

# Insertar el bloque (sin ']') antes del ']' de cierre original
new_content = content_sin_bloque[:idx_close_original] + bloque_sin_cierre + "\n" + content_sin_bloque[idx_close_original:]

path.write_text(new_content, encoding="utf-8")
print(f"[OK] Bloque 6-10 reinsertado antes del cierre de NUEVOS.")
print(f"[OK] Longitud final: {len(new_content)} chars, {new_content.count(chr(10))} lineas.")

# 5. Verificación rápida: los 10 títulos deben aparecer una sola vez cada uno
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
    count = new_content.count(f'"titulo": "{t}"')
    status = "OK " if count == 1 else "FAIL"
    if count != 1:
        all_ok = False
    print(f"  [{status}] ({count}x) {t}")

if not all_ok:
    raise SystemExit("[ERROR] Algun titulo no aparece exactamente una vez. Revisar.")
print("[OK] Verificacion de titulos pasada.")