import pathlib

path = pathlib.Path("scripts/_seed_textos_c2.py")
content = path.read_text(encoding="utf-8")

# Frase a añadir al final del texto "La ciudad como texto"
old = 'Es reconocer que el espacio no es neutro, que está cargado de historia, de poder, de memoria. Y es, en última instancia, una forma de ejercer la ciudadanía: solo quien entiende cómo está hecha la ciudad puede proponer cómo transformarla.'
new = 'Es reconocer que el espacio no es neutro, que está cargado de historia, de poder, de memoria. Y es, en última instancia, una forma de ejercer la ciudadanía: solo quien entiende cómo está hecha la ciudad puede proponer cómo transformarla. Leer la ciudad, en definitiva, es una forma de resistir a la ciudad que nos quieren imponer, y de reclamar el derecho a habitarla de otra manera, más atenta, más crítica, más humana.'

if old not in content:
    raise SystemExit("[ERROR] No se encontró el fragmento a ampliar en 'La ciudad como texto'.")

count = content.count(old)
if count != 1:
    raise SystemExit(f"[ERROR] El fragmento aparece {count} veces, debería ser 1.")

content = content.replace(old, new, 1)

# Verificar
if new not in content:
    raise SystemExit("[ERROR] El reemplazo no se aplicó.")

path.write_text(content, encoding="utf-8")
print("[OK] Texto 'La ciudad como texto' ampliado.")
print(f"[OK] Nueva longitud del archivo: {len(content)} chars")