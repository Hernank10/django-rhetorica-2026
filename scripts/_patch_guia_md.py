from pathlib import Path

p = Path("scripts/_fix_guia_cert_md.py")
src = p.read_text(encoding="utf-8")
cambios_aplicados = 0

# ══════════════════════════════════════════════════════════════════
# 1. Extender DICC con cuantos/cuantas/especifico
# ══════════════════════════════════════════════════════════════════
old1 = '    "estan": "están",\n}'
new1 = '''    "estan": "están",
    "cuantos": "cuántos", "cuantas": "cuántas",
    "cuanto": "cuánto", "cuanta": "cuánta",
    "especifico": "específico", "especifica": "específica",
    "especificos": "específicos", "especificas": "específicas",
}'''
if old1 in src:
    src = src.replace(old1, new1)
    cambios_aplicados += 1
    print("[1/3] [OK] DICC extendido")
else:
    print("[1/3] [FAIL] bloque DICC no encontrado")

# ══════════════════════════════════════════════════════════════════
# 2. Fix _insertar_signo: poner ¿ dentro del bold
# ══════════════════════════════════════════════════════════════════
old2 = '''                    if frag_stripped.startswith('"') or frag_stripped.startswith("'"):
                        q = frag_stripped[0]
                        nuevo = q + "\u00bf" + frag_stripped[1:]
                    elif frag_stripped.startswith("- ") or frag_stripped.startswith("* "):
                        # Bullet point
                        bullet = frag_stripped[:2]
                        nuevo = bullet + "\u00bf" + frag_stripped[2:]
                    else:
                        nuevo = "\u00bf" + frag_stripped'''

new2 = '''                    # Prioridad 1: bullet + bold "- **Texto?"
                    m = re.match(r'^(- |\\* )(\\*\\*|__)(.+)$', frag_stripped)
                    if m:
                        bullet, mark, rest = m.groups()
                        nuevo = f"{bullet}{mark}\u00bf{rest}"
                    # Prioridad 2: bullet simple "- Texto?"
                    elif re.match(r'^(- |\\* )', frag_stripped):
                        m = re.match(r'^(- |\\* )(.+)$', frag_stripped)
                        bullet, rest = m.groups()
                        nuevo = f"{bullet}\u00bf{rest}"
                    # Prioridad 3: bold sin bullet "**Texto?"
                    elif re.match(r'^(\\*\\*|__)', frag_stripped):
                        m = re.match(r'^(\\*\\*|__)(.+)$', frag_stripped)
                        mark, rest = m.groups()
                        nuevo = f"{mark}\u00bf{rest}"
                    # Prioridad 4: comillas
                    elif frag_stripped.startswith('"') or frag_stripped.startswith("'"):
                        q = frag_stripped[0]
                        nuevo = q + "\u00bf" + frag_stripped[1:]
                    else:
                        nuevo = "\u00bf" + frag_stripped'''

if old2 in src:
    src = src.replace(old2, new2)
    cambios_aplicados += 1
    print("[2/3] [OK] _insertar_signo mejorado (¿ dentro del bold)")
else:
    print("[2/3] [FAIL] bloque SIGNOS no encontrado")
    if "frag_stripped.startswith" in src:
        print("      Existe pero no coincide exacto. Buscando variantes...")
        # Intentar variantes por si acentos o whitespace
        import re as _re
        candidates = _re.findall(r"if frag_stripped\.startswith[^\n]+", src)
        for c in candidates[:3]:
            print(f"      > {c[:100]}")

# ══════════════════════════════════════════════════════════════════
# 3. Añadir fix_question_starters antes de "# ANALISIS"
# ══════════════════════════════════════════════════════════════════
old3 = "# ══════════════════════════════════════════════════════════════════\n# ANALISIS"
new3 = '''# ══════════════════════════════════════════════════════════════════
# POST-PROCESO: question starters despues de \u00bf
# ══════════════════════════════════════════════════════════════════
QUESTION_STARTERS = {
    "que": "qu\u00e9", "quien": "qui\u00e9n", "quienes": "qui\u00e9nes",
    "cual": "cu\u00e1l", "cuales": "cu\u00e1les",
    "como": "c\u00f3mo", "cuando": "cu\u00e1ndo", "donde": "d\u00f3nde",
    "cuanto": "cu\u00e1nto", "cuanta": "cu\u00e1nta",
    "cuantos": "cu\u00e1ntos", "cuantas": "cu\u00e1ntas",
}

def fix_question_starters(texto):
    def repl(m):
        word = m.group(1)
        low = word.lower()
        if low in QUESTION_STARTERS:
            fixed = QUESTION_STARTERS[low]
            if word[0].isupper():
                fixed = fixed[0].upper() + fixed[1:]
            return "\u00bf" + fixed
        return m.group(0)
    return re.sub(r"\u00bf([A-Za-z\u00c1\u00c9\u00cd\u00d3\u00da\u00d1\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1]+)", repl, texto)


# ══════════════════════════════════════════════════════════════════
# ANALISIS'''

if old3 in src:
    src = src.replace(old3, new3, 1)
    cambios_aplicados += 1
    print("[3/3] [OK] fix_question_starters añadido")
else:
    print("[3/3] [FAIL] marker # ANALISIS no encontrado")

# ══════════════════════════════════════════════════════════════════
# 4. Llamar fix_question_starters después de aplicar_signos
# ══════════════════════════════════════════════════════════════════
old4 = '''if signos_pendientes:
    nuevo_texto, cambios_signos = aplicar_signos(nuevo_texto, signos_pendientes)
else:
    cambios_signos = []'''
new4 = '''if signos_pendientes:
    nuevo_texto, cambios_signos = aplicar_signos(nuevo_texto, signos_pendientes)
    nuevo_texto = fix_question_starters(nuevo_texto)
else:
    cambios_signos = []'''
if old4 in src:
    src = src.replace(old4, new4)
    cambios_aplicados += 1
    print("[+1]  [OK] llamada fix_question_starters añadida")
else:
    print("[+1]  [FAIL] bloque aplicar_signos no encontrado")

# ══════════════════════════════════════════════════════════════════
# Guardar
# ══════════════════════════════════════════════════════════════════
if cambios_aplicados == 0:
    print("\n[FAIL] Ningun cambio aplicado. El archivo no se modifica.")
else:
    p.write_text(src, encoding="utf-8")
    print(f"\n[OK] Patch aplicado: {cambios_aplicados}/4 cambios")
    print(f"     Nuevo tamano: {len(src)} chars")