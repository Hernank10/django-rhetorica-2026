"""
v36 - C1 analisis critico discurso institucional (cierre de v14):
  Corrige lo que quedo pendiente tras v14:
    - "cambió" -> "cambio" (sustantivo) en texto y ej.6
    - sinecdoque -> sinécdoque
    - que tropo / que fenómeno -> qué (interrogativas)
    - como se hizo -> cómo se hizo (interrogativa indirecta)
    - hiperboles -> hipérboles
    - Seleccion multiple -> Selección múltiple
"""
import json, re, sys
from pathlib import Path

JSON_PATH = Path("scripts/_lectura_textos_demo.json")
data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

TILDES = [
    # texto
    (r'\"cambió\"', '"cambio"'),
    (r'\(sinecdoque\)', '(sinécdoque)'),
    # ejercicios
    (r'\bSeleccion multiple\b', 'Selección múltiple'),
    (r'\breforma,\s+cambió,\s+transformación\b', 'reforma, cambio, transformación'),
    (r'\bhiperboles\b', 'hipérboles'),
]

REDACCION = [
    # Interrogativas tras coma en ejercicios 8 y 13
    (r',\s+que\s+tropo\s+aparece\?', ', ¿qué tropo aparece?'),
    (r',\s+que\s+fenómeno\s+discursivo\s+aparece\?', ', ¿qué fenómeno discursivo aparece?'),
    # Interrogativa indirecta en ej. 10A
    (r'describe\s+como\s+se\s+hizo\s+el\s+análisis', 'describe cómo se hizo el análisis'),
]

def aplicar(lista, texto):
    total = 0
    for pat, repl in lista:
        texto, n = re.subn(pat, repl, texto)
        total += n
    return texto, total

TOTAL_TILDES = 0
TOTAL_RED = 0
ENCONTRADO = False

for t in data:
    if "discurso institucional" not in t.get("titulo", "").lower():
        continue
    ENCONTRADO = True

    for campo in ("titulo", "cuerpo", "fuente"):
        if isinstance(t.get(campo), str):
            t[campo], n = aplicar(TILDES, t[campo]); TOTAL_TILDES += n
            t[campo], n = aplicar(REDACCION, t[campo]); TOTAL_RED += n

    ejercicios = t.get("ejercicios", [])
    for ej in ejercicios:
        if isinstance(ej.get("enunciado"), str):
            ej["enunciado"], n = aplicar(TILDES, ej["enunciado"]); TOTAL_TILDES += n
            ej["enunciado"], n = aplicar(REDACCION, ej["enunciado"]); TOTAL_RED += n
        if isinstance(ej.get("payload"), dict):
            for i, op in enumerate(ej["payload"].get("opciones", [])):
                nuevo, n = aplicar(TILDES, str(op))
                if n:
                    ej["payload"]["opciones"][i] = nuevo; TOTAL_TILDES += n
                nuevo, n = aplicar(REDACCION, str(op))
                if n:
                    ej["payload"]["opciones"][i] = nuevo; TOTAL_RED += n

    print(f"[OK] {t['titulo']}")
    print(f"  Ejercicios: {len(ejercicios)}")
    print(f"  Tildes:    {TOTAL_TILDES}")
    print(f"  Redacción: {TOTAL_RED}")
    break

if not ENCONTRADO:
    print("[FAIL] No se encontro 'Análisis crítico del discurso institucional'")
    sys.exit(1)

JSON_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

print()
print("=" * 68)
print("RESUMEN")
print("=" * 68)
print(f"  Tildes aplicadas:    {TOTAL_TILDES}")
print(f"  Redacción aplicada:  {TOTAL_RED}")
print(f"  Total cambios:       {TOTAL_TILDES + TOTAL_RED}")
print(f"  JSON actualizado:    {JSON_PATH.stat().st_size} bytes")
print("=" * 68)
print("[OK] *** CIERRE DE v14: pendientes resueltos ***")