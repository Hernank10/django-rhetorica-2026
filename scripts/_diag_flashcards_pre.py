"""
DIAGNOSTICO PRE-IMPLEMENTACION: flashcards_sesion
Solo lectura. NO modifica nada.

Objetivo: entender que ya existe antes de crear la nueva vista de flashcards.

Secciones:
  [1] URLs actuales de flashcards
  [2] Vistas existentes (flashcards_lectura, flashcards_verificar)
  [3] Endpoint /flashcards/verificar/ (que hace exactamente)
  [4] Template actual (estructura, bloques, contenido)
  [5] Modelo TecnicaLectura (contenido disponible para la carta)
  [6] Modelo ProgresoTecnicaLectura (ya verificado, pero confirmar)
  [7] Logica SRS existente (si hay)
  [8] URLs y templates de referencia (para no duplicar)
  [9] Recomendaciones para la nueva vista
"""
import os
import sys
import re
import inspect
from pathlib import Path

sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.urls import get_resolver, URLPattern, URLResolver

def header(n, title):
    print()
    print("=" * 78)
    print(f"[{n}] {title}")
    print("=" * 78)

def sub(title):
    print(f"\n  -- {title} --")

def read_file(path):
    p = Path(path)
    if p.exists():
        return p.read_text(encoding="utf-8", errors="replace")
    return None

# ══════════════════════════════════════════════════════════════════
# [1] URLs ACTUALES DE FLASHCARDS
# ══════════════════════════════════════════════════════════════════
header(1, "URLs actuales de flashcards")

resolver = get_resolver()

def walk(patterns, prefix=""):
    rows = []
    for p in patterns:
        if isinstance(p, URLPattern):
            full = prefix + str(p.pattern)
            if "flashcard" in full.lower() or "verificar" in full.lower():
                rows.append((full, p.name, getattr(p.callback, "__name__", "?")))
        elif isinstance(p, URLResolver):
            rows.extend(walk(p.url_patterns, prefix + str(p.pattern)))
    return rows

urls = walk(resolver.url_patterns)
for pattern, name, callback in urls:
    print(f"  {pattern:<50} name={name or '—':<25} cb={callback}")

if not urls:
    print("  (no se encontraron URLs de flashcards)")


# ══════════════════════════════════════════════════════════════════
# [2] VISTAS EXISTENTES
# ══════════════════════════════════════════════════════════════════
header(2, "Vistas existentes en views_lectura.py")

from core import views_lectura as vl

vistas = [n for n in dir(vl) if n.startswith("flashcards") or n == "flashcards_verificar"]
if not vistas:
    print("  (no se encontraron vistas de flashcards)")
else:
    for nombre in vistas:
        fn = getattr(vl, nombre)
        try:
            sig = inspect.signature(fn)
            print(f"  {nombre}{sig}")
            # Docstring
            doc = inspect.getdoc(fn)
            if doc:
                print(f"    {doc[:100]}")
        except Exception as e:
            print(f"  {nombre}  (error: {e})")


# ══════════════════════════════════════════════════════════════════
# [3] ENDPOINT /flashcards/verificar/
# ══════════════════════════════════════════════════════════════════
header(3, "Endpoint /flashcards/verificar/")

if hasattr(vl, "flashcards_verificar"):
    fn = vl.flashcards_verificar
    print(f"  Funcion: {fn.__name__}")
    print(f"  Signature: {inspect.signature(fn)}")

    # Leer el codigo fuente
    try:
        src = inspect.getsource(fn)
        print("\n  Codigo fuente:")
        print("  " + "-" * 76)
        for line in src.split("\n"):
            print(f"  {line}")
        print("  " + "-" * 76)
    except Exception as e:
        print(f"  (no se pudo leer el codigo: {e})")

    # Analizar el codigo
    src = inspect.getsource(fn)
    print("\n  Analisis:")
    checks = {
        "Recibe calificacion": "calificacion" in src or "rating" in src or "respuesta" in src,
        "Actualiza facilidad": "facilidad" in src,
        "Actualiza intervalo_dias": "intervalo_dias" in src,
        "Actualiza repeticiones": "repeticiones" in src,
        "Actualiza proxima_revision": "proxima_revision" in src,
        "Actualiza estado": "estado" in src,
        "Usa timezone.now()": "timezone.now" in src or "datetime.now" in src,
        "Usa date.today()": "date.today" in src,
        "Devuelve JSON": "JsonResponse" in src or "json" in src,
        "Usa SM-2": "sm2" in src.lower() or "sm_2" in src.lower(),
        "Usa factor 2.5": "2.5" in src,
    }
    for check, resultado in checks.items():
        print(f"    [{'OK' if resultado else 'NO'}] {check}")
else:
    print("  [WARN] No se encontro la funcion flashcards_verificar")


# ══════════════════════════════════════════════════════════════════
# [4] TEMPLATE ACTUAL
# ══════════════════════════════════════════════════════════════════
header(4, "Template actual de flashcards")

TPL_ACTUAL = Path("core/templates/core/lectura/flashcards_lectura.html")
if TPL_ACTUAL.exists():
    content = TPL_ACTUAL.read_text(encoding="utf-8")
    size = len(content)
    lines = content.count("\n") + 1
    print(f"  Ruta: {TPL_ACTUAL}")
    print(f"  Tamano: {size} bytes, {lines} lineas")

    # Estructura
    print("\n  Estructura:")
    blocks = re.findall(r"{%\s*block\s+(\w+)", content)
    if blocks:
        for b in blocks:
            print(f"    block '{b}'")
    extends = re.search(r"{%\s*extends\s+['\"]([^'\"]+)", content)
    if extends:
        print(f"    extends '{extends.group(1)}'")

    # Formularios y JS
    if "<form" in content:
        print("    [OK] Tiene formularios")
    if "<script" in content:
        print("    [OK] Tiene JavaScript inline")
    if "{% csrf_token %}" in content:
        print("    [OK] Tiene CSRF token")

    # Elementos clave
    print("\n  Elementos:")
    checks = {
        "Contador 'X de Y'": "completadas" in content or "pendientes" in content,
        "Botón 'Practica'": "Practica" in content or "practica" in content,
        "Mensaje SRS": "volverás a verla" in content or "volveras a verla" in content,
        "Uso de 'progreso' en template": "progreso" in content,
        "Uso de 'estado'": "estado" in content,
    }
    for check, resultado in checks.items():
        print(f"    [{'OK' if resultado else 'NO'}] {check}")
else:
    print(f"  [WARN] No se encontro {TPL_ACTUAL}")

# Buscar otros templates de flashcards
print("\n  Otros templates de flashcards:")
for tpl in Path("core/templates").rglob("*flashcard*"):
    print(f"    {tpl}")
for tpl in Path("core/templates").rglob("*verificar*"):
    print(f"    {tpl}")


# ══════════════════════════════════════════════════════════════════
# [5] MODELO TecnicaLectura
# ══════════════════════════════════════════════════════════════════
header(5, "Modelo TecnicaLectura (contenido para la carta)")

try:
    from core.models_lectura import TecnicaLectura
except ImportError:
    from core.models import TecnicaLectura

print(f"  Modelo: {TecnicaLectura._meta.label}")
print(f"\n  Campos:")
for f in TecnicaLectura._meta.fields:
    tipo = f.__class__.__name__
    extra = ""
    if f.is_relation:
        extra = f" -> {f.related_model._meta.label}"
    elif f.choices:
        extra = f" (choices: {len(f.choices)})"
    print(f"    {f.name:<22} {tipo:<22}{extra}")

# Verificar campos utiles para la carta
print("\n  Contenido disponible para la carta:")
campos_carta = {
    "titulo": "Titulo de la tecnica (frente o contexto)",
    "teoria": "Explicacion teorica (frente)",
    "regla": "Regla practica (dorso)",
    "ejemplo_correcto": "Ejemplo bueno (dorso)",
    "ejemplo_incorrecto": "Ejemplo malo (dorso)",
    "explicacion": "Explicacion adicional (dorso)",
    "nivel_mcer": "Nivel (para filtrar)",
    "proceso": "Proceso cognitivo (para filtrar)",
}
for campo, uso in campos_carta.items():
    existe = hasattr(TecnicaLectura, campo)
    # Ver si tiene contenido en el primer registro
    tiene_dato = False
    try:
        t = TecnicaLectura.objects.filter(**{f"{campo}__isnull": False}).exclude(**{campo: ""}).first()
        tiene_dato = t is not None
    except Exception:
        pass
    estado = "[OK]" if existe else "[FALTA]"
    dato = "(con datos)" if tiene_dato else "(vacio)"
    print(f"    {estado} {campo:<22} {dato:<12} — {uso}")


# ══════════════════════════════════════════════════════════════════
# [6] MODELO ProgresoTecnicaLectura (recordatorio)
# ══════════════════════════════════════════════════════════════════
header(6, "Modelo ProgresoTecnicaLectura (recordatorio)")

try:
    from core.models_lectura import ProgresoTecnicaLectura
except ImportError:
    from core.models import ProgresoTecnicaLectura

print(f"  Modelo: {ProgresoTecnicaLectura._meta.label}")
print(f"  Registros: {ProgresoTecnicaLectura.objects.count()}")
print(f"\n  Campos clave para el SRS:")
for campo in ["estado", "facilidad", "intervalo_dias", "repeticiones", "proxima_revision", "ultima_revision"]:
    f = ProgresoTecnicaLectura._meta.get_field(campo)
    print(f"    {campo:<20} {f.__class__.__name__}")


# ══════════════════════════════════════════════════════════════════
# [7] LOGICA SRS EXISTENTE
# ══════════════════════════════════════════════════════════════════
header(7, "Logica SRS existente")

# Buscar en todo core/ si hay alguna funcion que calcule SRS
srs_hits = []
for py in Path("core").rglob("*.py"):
    if "migrations" in str(py):
        continue
    try:
        c = py.read_text(encoding="utf-8", errors="replace")
        if any(k in c.lower() for k in ["sm2", "sm-2", "super_memo", "supermemo"]):
            srs_hits.append((py, "SM-2 explicito"))
        if "facilidad" in c and "intervalo" in c:
            srs_hits.append((py, "facilidad + intervalo"))
    except Exception:
        pass

if srs_hits:
    print("  Archivos con logica SRS:")
    for py, motivo in srs_hits[:10]:
        print(f"    {py}  ({motivo})")
else:
    print("  [WARN] No se encontro logica SRS explicita en el codigo")
    print("         Habra que implementarla en el nuevo endpoint.")


# ══════════════════════════════════════════════════════════════════
# [8] REFERENCIAS (para no duplicar)
# ══════════════════════════════════════════════════════════════════
header(8, "URLs y templates de referencia")

print("\n  Otras vistas de lectura:")
print("    /lectura/                    → indice_lectura")
print("    /lectura/<id>/               → texto_detalle")
print("    /lectura/flashcards/         → flashcards_lectura (actual)")
print("    /lectura/flashcards/verificar/ → flashcards_verificar (POST)")
print("    /lectura/progreso/           → mi_progreso_lectura")

print("\n  Templates relacionados:")
for tpl in [
    "core/templates/core/lectura/indice.html",
    "core/templates/core/lectura/flashcards_lectura.html",
    "core/templates/core/lectura/texto_detalle.html",
]:
    p = Path(tpl)
    if p.exists():
        size = p.stat().st_size
        print(f"    [OK] {tpl}  ({size} bytes)")
    else:
        print(f"    [FALTA] {tpl}")


# ══════════════════════════════════════════════════════════════════
# [9] RECOMENDACIONES
# ══════════════════════════════════════════════════════════════════
header(9, "RECOMENDACIONES para flashcards_sesion")

print("""
  BASADO EN EL DIAGNOSTICO ANTERIOR Y ESTE:

  1. Vista actual (flashcards_lectura):
     - Es un CATALOGO, no un flashcard
     - Lee ProgresoTecnicaLectura (por eso muestra 'X de Y')
     - NO permite calificar
     - El mensaje SRS es decorativo

  2. Endpoint existente (flashcards_verificar):
     - Hay que ver su codigo exacto (seccion 3)
     - Si ya actualiza facilidad/intervalo/facilidad, REUTILIZARLO
     - Si no, crear logica SM-2 nueva

  3. Template nuevo necesario:
     - flashcards_sesion.html (carta flip + 3 botones)
     - Puede EXTENDER el base.html o el base de estudiante
     - No tocar flashcards_lectura.html (mantener el catalogo actual)

  4. Vista nueva necesaria:
     - flashcards_sesion (GET: 1 carta vencida)
     - flashcards_calificar (POST: calificar + devolver siguiente)
     - O reutilizar flashcards_verificar existente si ya hace esto

  5. Modelo SRS:
     - ProgresoTecnicaLectura ya tiene todos los campos
     - Proxima_revision es DateField (no DateTimeField)
     - Usar timezone.now() para ultima_revision/actualizado_en

  6. Contenido de la carta:
     - Frente: teoria (o regla)
     - Dorso: regla + ejemplo_correcto + ejemplo_incorrecto
     - Si falta contenido en TecnicaLectura, mostrar titulo como fallback

  7. NO TOCAR:
     - flashcards_lectura.html (mantener como catalogo)
     - URL /lectura/flashcards/ actual
     - ProgresoTecnicaLectura (ya esta correcto)
""")

print("=" * 78)
print("*** DIAGNOSTICO COMPLETO — sin cambios en BD ***")
print("=" * 78)