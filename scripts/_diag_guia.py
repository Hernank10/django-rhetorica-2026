"""
DIAGNOSTICO PRE-SUBIDA DE LA GUIA DE CERTIFICADOS
Solo lectura. No modifica nada.

Verifica:
  [1] Archivo docs/GUIA_CERTIFICADOS.md existe (o falta)
  [2] Encoding del archivo (BOM / sin BOM)
  [3] Carpeta docs/ trackeada en git
  [4] ¿El archivo ya está en git? (¿re-subida?)
  [5] Git status (cambios pendientes)
  [6] Último commit
  [7] Tags v3.4.7* (¿ya existe tag de la guía?)
  [8] docs/README.md existe (para enlazar la guía)
  [9] .gitignore no bloquea docs/GUIA_CERTIFICADOS.md
  [10] Resumen + acciones recomendadas
"""
import os, sys, subprocess, re
from pathlib import Path

OK, WARN, FAIL, ACCIONES = [], [], [], []

def ok(m):     OK.append(m);       print(f"  [OK]   {m}")
def warn(m):   WARN.append(m);     print(f"  [WARN] {m}")
def fail(m):   FAIL.append(m);     print(f"  [FAIL] {m}")
def accion(m): ACCIONES.append(m)

def header(n, title):
    print(); print("=" * 78); print(f"[{n}] {title}"); print("=" * 78)

def run_git(cmd):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=20)
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    except Exception as e:
        return -1, "", str(e)

def tiene_bom(path):
    try:
        with open(path, "rb") as f:
            return f.read(3) == b"\xef\xbb\xbf"
    except Exception:
        return None

GUIA = Path("docs/GUIA_CERTIFICADOS.md")
README_DOCS = Path("docs/README.md")

# ══════════════════════════════════════════════════════════════════
# [1] Archivo existe
# ══════════════════════════════════════════════════════════════════
header(1, "Archivo docs/GUIA_CERTIFICADOS.md")

if GUIA.exists():
    size = GUIA.stat().st_size
    n_lineas = sum(1 for _ in GUIA.open(encoding="utf-8", errors="replace"))
    print(f"  Tamaño:  {size} bytes")
    print(f"  Líneas:  {n_lineas}")

    if size < 1000:
        fail(f"Archivo muy pequeño ({size} bytes) — parece vacío o truncado")
        accion("Revisar el contenido del archivo antes de subirlo")
    elif size < 5000:
        warn(f"Archivo pequeño ({size} bytes) — ¿es la guía completa?")
        accion("Verificar que el archivo contiene la guía entera")
    else:
        ok(f"Archivo presente ({size} bytes, {n_lineas} líneas)")

    # Verificar que empieza con el título esperado
    try:
        primera = GUIA.read_text(encoding="utf-8", errors="replace").split("\n")[0]
        print(f"  Primera línea: {primera[:80]!r}")
        if "certificado" in primera.lower():
            ok("Empieza con el título esperado")
        else:
            warn("La primera línea no menciona 'certificado'")
            accion("Verificar que el archivo es la guía correcta")
    except Exception as e:
        warn(f"No se pudo leer la primera línea: {e}")

else:
    fail("Archivo NO existe")
    accion("Crear docs/GUIA_CERTIFICADOS.md antes de subirlo")
    accion("Usar: [System.IO.File]::WriteAllText con UTF8Encoding($false)")

# ══════════════════════════════════════════════════════════════════
# [2] Encoding (BOM)
# ══════════════════════════════════════════════════════════════════
header(2, "Encoding del archivo")

if GUIA.exists():
    bom = tiene_bom(GUIA)
    if bom is True:
        fail("El archivo tiene BOM (puede romper markdown en algunos visores)")
        accion("Reescribir sin BOM: ReadAllText + WriteAllText con UTF8Encoding($false)")
    elif bom is False:
        ok("Sin BOM")
    else:
        warn("No se pudo leer el archivo para verificar BOM")
else:
    warn("Archivo no existe, no se puede verificar encoding")

# ══════════════════════════════════════════════════════════════════
# [3] Carpeta docs/ trackeada
# ══════════════════════════════════════════════════════════════════
header(3, "Carpeta docs/ en git")

code, out, err = run_git("git ls-files docs/")
if code == 0 and out:
    ok(f"docs/ está trackeada (ejemplo: {out.split(chr(10))[0]})")
elif code == 0 and not out:
    fail("docs/ NO está trackeada en git")
    accion("Verificar que docs/ no está en .gitignore")
    accion("Ejecutar: git add docs/ (con al menos un archivo)")
else:
    warn(f"No se pudo verificar docs/ en git: {err}")

# ══════════════════════════════════════════════════════════════════
# [4] ¿Archivo ya en git?
# ══════════════════════════════════════════════════════════════════
header(4, "¿GUIA_CERTIFICADOS.md ya está en git?")

code, out, err = run_git("git ls-files docs/GUIA_CERTIFICADOS.md")
if code == 0 and out.strip():
    warn("El archivo YA está en git (re-subida / modificación)")
    accion("Si es una actualización: git add + commit con mensaje 'docs: actualizar guía'")
    accion("Si es la primera vez: ¿ya se commiteó en una sesión anterior?")
else:
    ok("El archivo NO está en git todavía (primera subida)")

# ══════════════════════════════════════════════════════════════════
# [5] Git status
# ══════════════════════════════════════════════════════════════════
header(5, "Git status")

code, out, err = run_git("git status --porcelain")
if code != 0:
    fail(f"git status falló: {err}")
else:
    if not out:
        ok("Working tree limpio")
    else:
        lineas = [l for l in out.split("\n") if l.strip()]
        print(f"  Cambios pendientes: {len(lineas)}")
        for l in lineas[:15]:
            print(f"    {l}")
        if len(lineas) > 15:
            print(f"    ... (+{len(lineas) - 15})")

        hay_guia = any("GUIA_CERTIFICADOS" in l for l in lineas)
        if hay_guia:
            ok("docs/GUIA_CERTIFICADOS.md aparece en git status")
        else:
            warn("docs/GUIA_CERTIFICADOS.md NO aparece en git status")
            accion("Verificar que el archivo existe y no está en .gitignore")

# ══════════════════════════════════════════════════════════════════
# [6] Último commit
# ══════════════════════════════════════════════════════════════════
header(6, "Último commit")

code, out, err = run_git("git log -1 --oneline")
if code == 0 and out:
    print(f"  {out}")
    ok(f"Commit actual: {out.split()[0]}")
else:
    warn(f"No se pudo leer último commit: {err}")

# ══════════════════════════════════════════════════════════════════
# [7] Tags v3.4.7*
# ══════════════════════════════════════════════════════════════════
header(7, "Tags v3.4.7* (guía de certificados)")

code, out, err = run_git('git tag --list "v3.4.7*"')
if code == 0:
    tags = [l for l in out.split("\n") if l.strip()]
    if not tags:
        ok("No hay tag v3.4.7* todavía (se creará después del commit)")
    else:
        print(f"  {len(tags)} tag(s):")
        for t in tags:
            print(f"    {t}")
        if "v3.4.7-lectura-guia-certificados" in tags:
            warn("Tag 'v3.4.7-lectura-guia-certificados' YA existe")
            accion("Si es un tag incorrecto: git tag -d + git push origin :refs/tags/...")
        else:
            ok("Tag v3.4.7-lectura-guia-certificados aún no existe (se creará)")

# ══════════════════════════════════════════════════════════════════
# [8] docs/README.md (para enlazar la guía)
# ══════════════════════════════════════════════════════════════════
header(8, "docs/README.md (para enlazar la guía)")

if README_DOCS.exists():
    contenido = README_DOCS.read_text(encoding="utf-8", errors="replace")
    ok(f"docs/README.md existe ({README_DOCS.stat().st_size} bytes)")

    if "GUIA_CERTIFICADOS" in contenido:
        ok("docs/README.md ya enlaza la guía")
    else:
        warn("docs/README.md NO enlaza la guía todavía")
        accion("Añadir enlace a GUIA_CERTIFICADOS.md en la sección 'Guías de uso'")
else:
    warn("docs/README.md NO existe")
    accion("Crear docs/README.md o añadir la guía a la documentación existente")

# ══════════════════════════════════════════════════════════════════
# [9] .gitignore no bloquea la guía
# ══════════════════════════════════════════════════════════════════
header(9, ".gitignore no bloquea docs/GUIA_CERTIFICADOS.md")

code, out, err = run_git("git check-ignore -v docs/GUIA_CERTIFICADOS.md")
if code == 0:
    # check-ignore devuelve 0 si el archivo ESTÁ ignorado
    fail("docs/GUIA_CERTIFICADOS.md está IGNORADO por .gitignore")
    print(f"    Regla que lo ignora: {out}")
    accion("Añadir excepción al .gitignore: !docs/GUIA_CERTIFICADOS.md")
elif code == 1:
    # check-ignore devuelve 1 si el archivo NO está ignorado (bien)
    ok("docs/GUIA_CERTIFICADOS.md NO está ignorado (se puede añadir)")
else:
    # code != 0 y != 1, algo raro (archivo no existe, etc.)
    if not GUIA.exists():
        warn("No se pudo verificar .gitignore (archivo no existe)")
    else:
        warn(f"git check-ignore devolvió código {code}: {err}")

# ══════════════════════════════════════════════════════════════════
# [10] Resumen
# ══════════════════════════════════════════════════════════════════
header(10, "RESUMEN")

print()
print(f"  OK:   {len(OK)}")
print(f"  WARN: {len(WARN)}")
print(f"  FAIL: {len(FAIL)}")

if FAIL:
    print()
    print("  *** FAILURES (bloquean la subida) ***")
    for f in FAIL:
        print(f"    [FAIL] {f}")

if WARN:
    print()
    print("  *** WARNINGS (revisar antes de subir) ***")
    for w in WARN:
        print(f"    [WARN] {w}")

if ACCIONES:
    print()
    print("  *** ACCIONES RECOMENDADAS (en orden) ***")
    for i, a in enumerate(ACCIONES, 1):
        print(f"    {i}. {a}")

# Veredicto
print()
print("=" * 78)
if FAIL:
    print("*** VEREDICTO: NO LISTO — resolver FAILURES antes de git add ***")
    print("=" * 78)
    sys.exit(1)
elif WARN:
    print("*** VEREDICTO: CASI LISTO — revisar WARNINGS ***")
    print("=" * 78)
    sys.exit(0)
else:
    print("*** VEREDICTO: LISTO PARA GIT ADD ***")
    print("=" * 78)
    sys.exit(0)