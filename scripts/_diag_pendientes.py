"""
DIAGNOSTICO DE PENDIENTES POST-v3.4.7
Solo lectura. No modifica nada.

Audita los 3 frentes pendientes:

  [A] Guia de certificados (docs/GUIA_CERTIFICADOS.md)
      - Secciones actuales vs esperadas (12)
      - Tamano, BOM, encoding
      - Script _completar_guia.py disponible?

  [B] Log de debug en produccion
      - print() o logger.debug() con 'DETALLE CURSO'
      - Cualquier otro print en views.py
      - Nivel de logging configurado

  [C] Proyecto de investigacion v2
      - Documento de proyecto existe?
      - Modulos nuevos documentados (cursos, recursos, biblioteca, evaluaciones)?
      - Hipotesis v2 reflejan la realidad actual?

Salida: veredicto por frente + acciones recomendadas.
"""
import os
import re
import sys
from pathlib import Path

OK, WARN, FAIL, ACCIONES = [], [], [], []

def ok(m):     OK.append(m);       print(f"  [OK]   {m}")
def warn(m):   WARN.append(m);     print(f"  [WARN] {m}")
def fail(m):   FAIL.append(m);     print(f"  [FAIL] {m}")
def accion(m): ACCIONES.append(m)

def header(n, title):
    print(); print("=" * 78); print(f"[{n}] {title}"); print("=" * 78)

def tiene_bom(path):
    try:
        with open(path, "rb") as f:
            return f.read(3) == b"\xef\xbb\xbf"
    except Exception:
        return None

# ══════════════════════════════════════════════════════════════════
# [A] GUIA DE CERTIFICADOS
# ══════════════════════════════════════════════════════════════════
header("A", "Guia de certificados (docs/GUIA_CERTIFICADOS.md)")

GUIA = Path("docs/GUIA_CERTIFICADOS.md")

if not GUIA.exists():
    fail("docs/GUIA_CERTIFICADOS.md NO existe")
    accion("Crear la guia (Notepad, UTF-8 sin BOM)")
else:
    size = GUIA.stat().st_size
    content = GUIA.read_text(encoding="utf-8", errors="replace")
    lineas = content.count("\n") + 1
    secciones = len(re.findall(r"^## ", content, re.MULTILINE))
    subsecciones = len(re.findall(r"^### ", content, re.MULTILINE))
    tablas = len(re.findall(r"^\|.*\|", content, re.MULTILINE))
    bloques_code = len(re.findall(r"^```", content, re.MULTILINE)) // 2
    bom = tiene_bom(GUIA)

    print(f"  Tamano:      {size} bytes")
    print(f"  Lineas:      {lineas}")
    print(f"  Secciones:   {secciones}/12")
    print(f"  Subsecciones: {subsecciones}")
    print(f"  Tablas:      {tablas} filas")
    print(f"  Bloques code: {bloques_code}")
    print(f"  BOM:         {'SI (mal)' if bom else 'NO (bien)'}")

    if secciones == 12:
        ok("Guia completa (12/12 secciones)")
    elif secciones >= 8:
        warn(f"Guia casi completa ({secciones}/12 secciones)")
        accion("Completar secciones faltantes")
    elif secciones >= 4:
        warn(f"Guia parcial ({secciones}/12 secciones) — funcional pero incompleta")
        accion("Completar secciones 5-12 con _completar_guia.py o manualmente")
    else:
        fail(f"Guia muy incompleta ({secciones}/12 secciones)")
        accion("Rehacer la guia completa")

    if bom:
        fail("El archivo tiene BOM (puede romper rendering)")
        accion("Reescribir sin BOM: ReadAllText + WriteAllText(UTF8Encoding($false))")
    else:
        ok("Sin BOM")

    # Secciones presentes
    secciones_presentes = re.findall(r"^## (\d+)\.", content, re.MULTILINE)
    if secciones_presentes:
        nums = sorted(int(n) for n in secciones_presentes)
        print(f"  Secciones numeradas: {nums}")
        faltantes = [n for n in range(1, 13) if n not in nums]
        if faltantes:
            warn(f"Secciones numericas faltantes: {faltantes}")
            accion(f"Anadir secciones {faltantes}")

# Script auxiliar _completar_guia.py
COMPLETAR = Path("scripts/_completar_guia.py")
if COMPLETAR.exists():
    ok(f"Script auxiliar disponible: {COMPLETAR.name} ({COMPLETAR.stat().st_size} bytes)")
else:
    warn("Script _completar_guia.py NO existe (fue borrado o nunca se creo)")
    accion("Recrear _completar_guia.py o completar manualmente")

# ══════════════════════════════════════════════════════════════════
# [B] LOG DE DEBUG
# ══════════════════════════════════════════════════════════════════
header("B", "Log de debug en produccion")

PATRON_DEBUG = re.compile(r"print\s*\(\s*['\"].*DETALLE CURSO|print\s*\(\s*f?['\"].*===|logger\.debug\s*\(")

archivos_views = list(Path("core").rglob("views*.py"))
hits_debug = []
hits_print = []

for archivo in archivos_views:
    try:
        for i, line in enumerate(archivo.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
            if "print(" in line and ("DETALLE" in line or "===" in line or "Curso encontrado" in line):
                hits_debug.append((archivo, i, line.strip()))
            elif "print(" in line and "def " not in line:
                hits_print.append((archivo, i, line.strip()))
    except Exception:
        pass

if hits_debug:
    fail(f"{len(hits_debug)} print() de debug encontrados:")
    for archivo, linea, texto in hits_debug[:5]:
        print(f"    {archivo}:{linea}")
        print(f"      -> {texto[:90]}")
    accion("Reemplazar print() de debug por logger.debug() o eliminarlo")
else:
    ok("No se encontraron print() con 'DETALLE CURSO'")

if hits_print and len(hits_print) > 0:
    warn(f"{len(hits_print)} print() genericos en views*.py:")
    for archivo, linea, texto in hits_print[:3]:
        print(f"    {archivo}:{linea}: {texto[:70]}")
    if len(hits_print) > 3:
        print(f"    ... (+{len(hits_print) - 3} mas)")
    accion("Revisar print() genericos: en produccion deberian ser logger.debug()")

# Verificar nivel de logging
settings_files = list(Path("django_retorica").rglob("settings*.py"))
for sf in settings_files:
    try:
        content = sf.read_text(encoding="utf-8", errors="replace")
        if "LOGGING" in content:
            ok(f"Configuracion LOGGING encontrada en {sf.name}")
            break
    except Exception:
        pass
else:
    warn("No hay configuracion LOGGING en settings (usa la de Django por defecto)")
    accion("Considerar anadir LOGGING en settings/prod.py")

# ══════════════════════════════════════════════════════════════════
# [C] PROYECTO DE INVESTIGACION v2
# ══════════════════════════════════════════════════════════════════
header("C", "Proyecto de investigacion v2")

# Buscar documento del proyecto
DOCS_INVESTIGACION = []
for nombre in ["PROYECTO_INVESTIGACION.md", "INVESTIGACION.md", "PROYECTO.md",
               "docs/PROYECTO_INVESTIGACION.md", "docs/INVESTIGACION.md"]:
    p = Path(nombre)
    if p.exists():
        DOCS_INVESTIGACION.append(p)

if DOCS_INVESTIGACION:
    ok(f"Documento de proyecto encontrado: {DOCS_INVESTIGACION[0]}")
    content = DOCS_INVESTIGACION[0].read_text(encoding="utf-8", errors="replace")
    size = DOCS_INVESTIGACION[0].stat().st_size
    print(f"    Tamano: {size} bytes")

    # Modulos documentados
    modulos_actuales = {
        "cursos": "cursos" in content.lower(),
        "recursos": "recursos" in content.lower(),
        "biblioteca": "biblioteca" in content.lower(),
        "evaluaciones": "evaluaci" in content.lower(),
        "logros": "logros" in content.lower(),
        "ranking": "ranking" in content.lower(),
        "gramatica": "gram" in content.lower(),
        "sintaxis": "sintaxis" in content.lower(),
    }

    print("    Modulos mencionados en el documento:")
    faltantes_modulos = []
    for mod, presente in modulos_actuales.items():
        estado = "OK" if presente else "FALTA"
        print(f"      [{estado}] {mod}")
        if not presente:
            faltantes_modulos.append(mod)

    if faltantes_modulos:
        warn(f"{len(faltantes_modulos)} modulos no documentados en el proyecto")
        accion(f"Documentar en el proyecto de investigacion: {', '.join(faltantes_modulos)}")
    else:
        ok("Todos los modulos estan documentados")

    # Hipotesis
    hipotesis = len(re.findall(r"^### H\d+", content, re.MULTILINE))
    print(f"    Hipotesis documentadas: {hipotesis}")
    if hipotesis >= 7:
        ok(f"Proyecto con {hipotesis} hipotesis (v2 completo)")
    elif hipotesis >= 5:
        warn(f"Proyecto con {hipotesis} hipotesis (v1 o parcial)")
        accion("Actualizar a v2 con las 7 hipotesis (incluye H5, H6, H7)")
    else:
        fail("Proyecto sin hipotesis o incompleto")
        accion("Rediseñar el proyecto de investigacion")

else:
    fail("Documento de proyecto de investigacion NO encontrado")
    accion("Crear el documento (puede pegarse del chat: proyecto de investigacion v2)")
    print("    Rutas buscadas: PROJECT_INVESTIGACION.md, INVESTIGACION.md, docs/...")

# Verificar si el README/CHANGELOG menciona los modulos nuevos
for doc in [Path("docs/README.md"), Path("docs/CHANGELOG.md")]:
    if doc.exists():
        content = doc.read_text(encoding="utf-8", errors="replace")
        if "cursos" in content.lower() and "recursos" in content.lower():
            ok(f"{doc.name} menciona cursos y recursos")
        else:
            warn(f"{doc.name} no menciona cursos/recursos")
            accion(f"Actualizar {doc.name} con los modulos nuevos")

# ══════════════════════════════════════════════════════════════════
# RESUMEN Y VEREDICTO
# ══════════════════════════════════════════════════════════════════
header("RESUMEN", "")

print()
print(f"  OK:   {len(OK)}")
print(f"  WARN: {len(WARN)}")
print(f"  FAIL: {len(FAIL)}")

if FAIL:
    print("\n  *** FAILURES ***")
    for f in FAIL:
        print(f"    [FAIL] {f}")

if WARN:
    print("\n  *** WARNINGS ***")
    for w in WARN:
        print(f"    [WARN] {w}")

if ACCIONES:
    print("\n  *** ACCIONES RECOMENDADAS (en orden) ***")
    for i, a in enumerate(ACCIONES, 1):
        print(f"    {i}. {a}")

print()
print("=" * 78)

# Veredicto por frente
print("VEREDICTO POR FRENTE:")
print()

# A - Guia
if GUIA.exists():
    secciones = len(re.findall(r"^## ", GUIA.read_text(encoding="utf-8", errors="replace"), re.MULTILINE))
    if secciones == 12:
        print(f"  [A] Guia:            COMPLETA (12/12)")
    elif secciones >= 4:
        print(f"  [A] Guia:            PARCIAL ({secciones}/12) — funcional")
    else:
        print(f"  [A] Guia:            INCOMPLETA ({secciones}/12)")
else:
    print(f"  [A] Guia:            NO EXISTE")

# B - Debug
if not hits_debug and not hits_print:
    print(f"  [B] Debug log:       LIMPIO")
elif not hits_debug:
    print(f"  [B] Debug log:       OK (solo {len(hits_print)} print genericos)")
else:
    print(f"  [B] Debug log:       {len(hits_debug)} print() de debug a limpiar")

# C - Proyecto
if DOCS_INVESTIGACION:
    print(f"  [C] Proyecto v2:     DOCUMENTADO")
elif any("proyecto" in str(p).lower() for p in Path("docs").rglob("*.md")) if Path("docs").exists() else False:
    print(f"  [C] Proyecto v2:     PARCIAL")
else:
    print(f"  [C] Proyecto v2:     NO DOCUMENTADO")

print()
print("=" * 78)

# Codigo de salida
if FAIL:
    sys.exit(1)
elif WARN:
    sys.exit(0)
else:
    print("*** TODO COMPLETO — sin pendientes ***")
    sys.exit(0)