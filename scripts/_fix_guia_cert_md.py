"""
_fix_guia_cert_md.py
Corrige tildes y redaccion en docs/GUIA_CERTIFICADOS.md
(la fuente real del texto de /lectura/guia-certificados/).

DRY-RUN por defecto. Con --apply escribe.
Backup automatico. Verifica re-renderizando.

Uso:
  python scripts/_fix_guia_cert_md.py                # dry-run
  python scripts/_fix_guia_cert_md.py --apply        # aplicar
"""
import os
import re
import sys
import shutil
import subprocess
from pathlib import Path
from datetime import datetime
from collections import Counter

print("=" * 78)
print("FIX: docs/GUIA_CERTIFICADOS.md")
print("=" * 78)

DRY_RUN = "--apply" not in sys.argv
print(f"Modo: {'APLICAR' if not DRY_RUN else 'DRY-RUN'}")

cwd = Path.cwd()
MD_PATH = cwd / "docs" / "GUIA_CERTIFICADOS.md"

if not MD_PATH.exists():
    print(f"\n[FAIL] No existe {MD_PATH}")
    print(f"       El texto deberia estar aqui. Verifica la vista.")
    sys.exit(1)

print(f"\n[0] Archivo fuente")
print(f"    {MD_PATH}")
print(f"    {MD_PATH.stat().st_size} bytes")

# ══════════════════════════════════════════════════════════════════
# DICCIONARIO: palabras sin tilde -> correctas
# ══════════════════════════════════════════════════════════════════
DICC = {
    # Acentos siempre
    "guia": "guía", "guias": "guías",
    "verificacion": "verificación",
    "codigo": "código", "codigos": "códigos",
    "unico": "único", "unica": "única",
    "unicos": "únicos", "unicas": "únicas",
    "modulo": "módulo", "modulos": "módulos",
    "descripcion": "descripción",
    "minimo": "mínimo", "minimos": "mínimos",
    "minima": "mínima", "minimas": "mínimas",
    "numero": "número", "numeros": "números",
    "certificacion": "certificación",
    "certificaciones": "certificaciones",
    "tecnico": "técnico", "tecnicos": "técnicos",
    "tecnica": "técnica", "tecnicas": "técnicas",
    "academico": "académico", "academica": "académica",
    "analisis": "análisis",
    "solucion": "solución",
    "informacion": "información",
    "anadir": "añadir", "anade": "añade",
    "emision": "emisión", "emitio": "emitió",
    "preve": "prevé",
    "boton": "botón", "botones": "botones",
    "digitos": "dígitos", "digito": "dígito",
    "tematicas": "temáticas",
    "aplicacion": "aplicación",
    "funcion": "función", "funciones": "funciones",
    "sesion": "sesión", "sesiones": "sesiones",
    "leccion": "lección", "lecciones": "lecciones",
    "opcion": "opción", "opciones": "opciones",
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
    "automatico": "automático", "automatica": "automática",
    "automaticos": "automáticos", "automaticas": "automáticas",
    "contrasena": "contraseña",
    "habra": "habrá",
    "envio": "envío",
    "tambien": "también",
    "asi": "así",
    "aqui": "aquí",
    "despues": "después",
    "ademas": "además",
    "quizas": "quizás",
    "rapido": "rápido", "rapida": "rápida",
    "facil": "fácil", "faciles": "fáciles",
    "dificil": "difícil",
    "basico": "básico", "basica": "básica",
    "basicos": "básicos", "basicas": "básicas",
    "tipico": "típico", "tipica": "típica",
    "logico": "lógico", "logica": "lógica",
    "espanol": "español",
    "ingles": "inglés",
    "frances": "francés",
    "aleman": "alemán",
    "linea": "línea", "lineas": "líneas",
    "pagina": "página", "paginas": "páginas",
    "seccion": "sección",
    "dia": "día", "dias": "días",
    "ultimo": "último", "ultima": "última",
    "manana": "mañana",
    "podras": "podrás", "podra": "podrá", "podran": "podrán",
    "tendra": "tendrá", "tendras": "tendrás",
    "sera": "será", "seran": "serán",
    "haria": "haría",
    "deberia": "debería",
    "podria": "podría",
    "estaran": "estarán",
    "estan": "están",
    "cuantos": "cuántos", "cuantas": "cuántas",
    "cuanto": "cuánto", "cuanta": "cuánta",
    "especifico": "específico", "especifica": "específica",
    "especificos": "específicos", "especificas": "específicas",
}

# ── Ambigüedades: se reportan pero NO se tocan automaticamente ──
AMBIGUAS = {
    "estas": ("estás", "determinante 'estas' vs verbo 'estás'"),
    "esta":  ("está",  "determinante 'esta' vs verbo 'está'"),
    "mas":   ("más",   "conjuncion arcaica 'mas' (= pero) vs adverbio 'más'"),
    "aun":   ("aún",   "adverbio 'aun' (= incluso) vs 'aún' (= todavía)"),
    "veras": ("verás", "sustantivo 'veras' (= verdades) vs futuro 'verás'"),
}

PATRON_DICC = re.compile(
    r"\b(" + "|".join(sorted(DICC, key=len, reverse=True)) + r")\b",
    re.IGNORECASE,
)
PATRON_AMBIGUAS = re.compile(
    r"\b(" + "|".join(AMBIGUAS) + r")\b",
    re.IGNORECASE,
)

# ══════════════════════════════════════════════════════════════════
# Deteccion de SIGNOS: preguntas sin ¿
# ══════════════════════════════════════════════════════════════════
def detectar_signos(texto):
    """
    Detecta preguntas sin ¿ en markdown.
    Ignora lineas que son headings (empiezan con #) porque
    ahi 'Cuantos...?' puede ser titulo de FAQ.
    Devuelve [(lineno, texto_original, texto_con_signo)].
    """
    out = []
    lineas = texto.split("\n")
    for lineno, line in enumerate(lineas, 1):
        # Ignorar headings de markdown (### Pregunta?)
        stripped = line.lstrip()
        if stripped.startswith("#"):
            continue
        
        # Buscar '?' sin '¿' en la misma "oracion"
        # Partir por . ! ? y ver fragmentos
        for frag in re.split(r"(?<=[.!])\s+", line):
            frag_stripped = frag.strip()
            if not frag_stripped:
                continue
            if "?" in frag_stripped and "¿" not in frag_stripped:
                if 5 < len(frag_stripped) < 300:
                    # Aplicar el signo: poner ¿ antes de la primera palabra
                    # pero respetar comillas: "es convincente?" -> "¿es convincente?"
                    # Si empieza por comillas, poner ¿ despues
                    # Prioridad 1: bullet + bold "- **Texto?"
                    m = re.match(r'^(- |\* )(\*\*|__)(.+)$', frag_stripped)
                    if m:
                        bullet, mark, rest = m.groups()
                        nuevo = f"{bullet}{mark}¿{rest}"
                    # Prioridad 2: bullet simple "- Texto?"
                    elif re.match(r'^(- |\* )', frag_stripped):
                        m = re.match(r'^(- |\* )(.+)$', frag_stripped)
                        bullet, rest = m.groups()
                        nuevo = f"{bullet}¿{rest}"
                    # Prioridad 3: bold sin bullet "**Texto?"
                    elif re.match(r'^(\*\*|__)', frag_stripped):
                        m = re.match(r'^(\*\*|__)(.+)$', frag_stripped)
                        mark, rest = m.groups()
                        nuevo = f"{mark}¿{rest}"
                    # Prioridad 4: comillas
                    elif frag_stripped.startswith('"') or frag_stripped.startswith("'"):
                        q = frag_stripped[0]
                        nuevo = q + "¿" + frag_stripped[1:]
                    else:
                        nuevo = "¿" + frag_stripped
                    out.append((lineno, frag_stripped, nuevo))
    return out


# ══════════════════════════════════════════════════════════════════
# Aplicar diccionario al markdown
# ══════════════════════════════════════════════════════════════════
def aplicar_diccionario(texto):
    """Aplica DICC al texto. Devuelve (nuevo_texto, cambios)."""
    cambios = []
    
    def repl(m):
        original = m.group(1)
        low = original.lower()
        if low not in DICC:
            return original
        correcta = DICC[low]
        # Preservar capitalizacion
        if original[0].isupper():
            correcta = correcta[0].upper() + correcta[1:]
        if original != correcta:
            cambios.append((original, correcta))
        return correcta
    
    nuevo = PATRON_DICC.sub(repl, texto)
    return nuevo, cambios


def detectar_ambiguas(texto):
    """Reporta ambiguas SIN modificarlas, con contexto."""
    out = []
    for m in PATRON_AMBIGUAS.finditer(texto):
        pal = m.group(1).lower()
        if pal not in AMBIGUAS:
            continue
        correcta, explicacion = AMBIGUAS[pal]
        ctx = texto[max(0, m.start()-50):m.end()+50].strip().replace("\n", " ")
        out.append({
            "palabra": pal,
            "sugerencia": correcta,
            "razon": explicacion,
            "contexto": ctx,
            "pos": m.start(),
        })
    return out


def aplicar_signos(texto, signos):
    """
    Aplica los signos pendientes.
    signos: [(lineno, original, con_signo)] devueltos por detectar_signos.
    """
    lineas = texto.split("\n")
    cambios = []
    # Agrupar por linea para evitar descolocar
    por_linea = {}
    for lineno, orig, nuevo in signos:
        por_linea.setdefault(lineno, []).append((orig, nuevo))
    
    for lineno, cambios_linea in por_linea.items():
        idx = lineno - 1
        if idx < 0 or idx >= len(lineas):
            continue
        for orig, nuevo in cambios_linea:
            if orig in lineas[idx]:
                lineas[idx] = lineas[idx].replace(orig, nuevo, 1)
                cambios.append((orig, nuevo))
    
    return "\n".join(lineas), cambios

# ══════════════════════════════════════════════════════════════════
# POST-PROCESO: question starters despues de ¿
# ══════════════════════════════════════════════════════════════════
QUESTION_STARTERS = {
    "que": "qué", "quien": "quién", "quienes": "quiénes",
    "cual": "cuál", "cuales": "cuáles",
    "como": "cómo", "cuando": "cuándo", "donde": "dónde",
    "cuanto": "cuánto", "cuanta": "cuánta",
    "cuantos": "cuántos", "cuantas": "cuántas",
}

def fix_question_starters(texto):
    def repl(m):
        word = m.group(1)
        low = word.lower()
        if low in QUESTION_STARTERS:
            fixed = QUESTION_STARTERS[low]
            if word[0].isupper():
                fixed = fixed[0].upper() + fixed[1:]
            return "¿" + fixed
        return m.group(0)
    return re.sub(r"¿([A-Za-zÁÉÍÓÚÑáéíóúñ]+)", repl, texto)


# ══════════════════════════════════════════════════════════════════
# ANALISIS
# ══════════════════════════════════════════════════════════════════
print(f"\n[1] Analizando contenido")

texto_original = MD_PATH.read_text(encoding="utf-8")
lineas_totales = len(texto_original.split("\n"))
palabras_totales = len(texto_original.split())

print(f"    lineas:   {lineas_totales}")
print(f"    palabras: {palabras_totales}")
print(f"    chars:    {len(texto_original)}")

# Detectar problemas
nuevo_texto, cambios_dicc = aplicar_diccionario(texto_original)
signos_pendientes = detectar_signos(nuevo_texto)
ambiguas = detectar_ambiguas(nuevo_texto)

# Reporte previo
counter = Counter(cambios_dicc)
n_seguras = len(cambios_dicc)
n_ambiguas = len(ambiguas)
n_signos = len(signos_pendientes)

print(f"\n[2] Resumen de problemas")
print(f"    ALTA seguras (aplicables):     {n_seguras}")
print(f"    ALTA ambiguas (NO se aplican): {n_ambiguas}")
print(f"    SIGNOS (falta ¿):              {n_signos}")

# Top palabras
if counter:
    print(f"\n    Top palabras a corregir:")
    for (mal, bien), n in counter.most_common(20):
        print(f"      {n:>3}x  {mal:<18} -> {bien}")

# Signos
if signos_pendientes:
    print(f"\n    Signos a añadir (primeros 10):")
    for lineno, orig, nuevo in signos_pendientes[:10]:
        print(f"      L{lineno}: {orig[:60]}")
        print(f"             -> {nuevo[:60]}")

# Ambigüedades
if ambiguas:
    print(f"\n    Ambiguedades detectadas (NO se tocan automaticamente):")
    for a in ambiguas[:10]:
        print(f"      '{a['palabra']}' -> posible '{a['sugerencia']}'")
        print(f"        razon: {a['razon']}")
        print(f"        ctx:   ...{a['contexto'][:80]}...")

# ══════════════════════════════════════════════════════════════════
# APLICAR
# ══════════════════════════════════════════════════════════════════
print(f"\n[3] {'APLICANDO' if not DRY_RUN else 'DRY-RUN'}")

if n_seguras + n_signos == 0:
    print(f"    [SKIP] Nada que corregir (idempotente).")
    sys.exit(0)

# Aplicar signos
if signos_pendientes:
    nuevo_texto, cambios_signos = aplicar_signos(nuevo_texto, signos_pendientes)
    nuevo_texto = fix_question_starters(nuevo_texto)
else:
    cambios_signos = []

total_cambios = n_seguras + len(cambios_signos)
print(f"    Cambios totales: {total_cambios}")

if DRY_RUN:
    print(f"\n    [DRY-RUN] No se escribio nada.")
    print(f"    Aplicar con: python scripts\\_fix_guia_cert_md.py --apply")
    sys.exit(0)

# Backup
ts = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_dir = cwd / "docs" / "backups" / f"guia_md_{ts}"
backup_dir.mkdir(parents=True, exist_ok=True)
bak = backup_dir / "GUIA_CERTIFICADOS.md"
shutil.copy2(MD_PATH, bak)
print(f"    Backup: {bak}")

# Escribir
MD_PATH.write_text(nuevo_texto, encoding="utf-8")
print(f"    [OK] Escrito {MD_PATH.stat().st_size} bytes")

# ══════════════════════════════════════════════════════════════════
# VERIFICAR: re-renderizar
# ══════════════════════════════════════════════════════════════════
print(f"\n[4] Verificando: re-renderizando /lectura/guia-certificados/")

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()

test_user, _ = User.objects.get_or_create(
    username="test_guia_fix",
    defaults={"is_active": True}
)
test_user.set_password("Test1234!")
test_user.save()

try:
    c = Client()
    c.login(username="test_guia_fix", password="Test1234!")
    r = c.get("/lectura/guia-certificados/")
    
    print(f"    status: {r.status_code}")
    if r.status_code == 200:
        html = r.content.decode("utf-8", errors="replace")
        
        # Verificar tildes clave
        checks = {
            "guía (con tilde)": "Guía" in html or "guía" in html,
            "verificación (con tilde)": "verificación" in html,
            "código (con tilde)": "código" in html,
            "único (con tilde)": "único" in html,
            "solución (con tilde)": "solución" in html,
            "certificación (con tilde)": "certificación" in html,
        }
        for k, v in checks.items():
            print(f"    [{'OK' if v else 'FAIL'}] {k}")
        
        # Detectar residuales
        residuales = []
        for pal in DICC:
            pat = re.compile(r"\b" + re.escape(pal) + r"\b")
            if pat.search(html):
                residuales.append(pal)
        
        if residuales:
            print(f"\n    [WARN] Aun quedan {len(residuales)} palabras sin tilde:")
            for p in residuales[:10]:
                print(f"      {p}")
        else:
            print(f"\n    [OK] 0 palabras sin tilde en el HTML renderizado")
finally:
    test_user.delete()

# ══════════════════════════════════════════════════════════════════
# manage.py check
# ══════════════════════════════════════════════════════════════════
print(f"\n[5] manage.py check")
r = subprocess.run(
    [sys.executable, "manage.py", "check"],
    capture_output=True, text=True
)
if r.returncode == 0:
    print(f"    [OK] pasa")
else:
    print(f"    [FAIL]")
    print(r.stdout); print(r.stderr)
    sys.exit(1)

print()
print("=" * 78)
print(f"*** FIX COMPLETADO: {total_cambios} correcciones ***")
print("=" * 78)
print()
print("Resumen:")
print(f"  - {n_seguras} tildes seguras corregidas")
print(f"  - {len(cambios_signos)} signos de interrogacion añadidos")
print(f"  - {n_ambiguas} ambiguas NO tocadas (revisar a mano si aplica)")
print()
print(f"Backup en: {backup_dir}")
print(f"Rollback:  Copy-Item {bak} {MD_PATH}")