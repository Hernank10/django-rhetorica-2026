"""
FIX: reemplaza print() de debug por logger.debug() en core/views_cursos_completo.py
Idempotente: si ya no hay prints, no hace nada.
"""
import sys
import re
from pathlib import Path

ARCHIVO = Path("core/views_cursos_completo.py")

print("=" * 78)
print("FIX: print() de debug en views_cursos_completo.py")
print("=" * 78)

if not ARCHIVO.exists():
    print(f"[FAIL] {ARCHIVO} no existe")
    sys.exit(1)

content = ARCHIVO.read_text(encoding="utf-8")
original = content

# ── 1. Ver cuántos print() hay ──────────────────────────────────
prints = re.findall(r'print\s*\(', content)
print(f"\n[1] print() encontrados: {len(prints)}")

if len(prints) == 0:
    print("[SKIP] No hay print() que reemplazar")
    sys.exit(0)

# ── 2. Anadir import logging si no esta ─────────────────────────
if "import logging" not in content:
    lines = content.split("\n")
    insert_at = 0
    for i, line in enumerate(lines):
        if line.startswith("import ") or line.startswith("from "):
            insert_at = i + 1
    # Insertar logging y logger
    lines.insert(insert_at, "")
    lines.insert(insert_at + 1, "import logging")
    lines.insert(insert_at + 2, "logger = logging.getLogger(__name__)")
    content = "\n".join(lines)
    print("[OK] Anadido: import logging + logger = logging.getLogger(__name__)")
else:
    print("[OK] import logging ya existe")

# ── 3. Reemplazos especificos ───────────────────────────────────
reemplazos = [
    (
        'print(f"=== DETALLE CURSO: {curso_slug} ===")',
        'logger.debug("=== DETALLE CURSO: %s ===", curso_slug)'
    ),
    (
        'print(f"✅ Curso encontrado: {curso.titulo} (ID: {curso.id})")',
        'logger.debug("Curso encontrado: %s (ID: %s)", curso.titulo, curso.id)'
    ),
    (
        'print(f"❌ Curso NO encontrado con slug: {curso_slug}")',
        'logger.warning("Curso NO encontrado con slug: %s", curso_slug)'
    ),
    (
        'print(f"  📂 Módulo: {modulo.titulo} - {lecciones.count()} lecciones")',
        'logger.debug("  Modulo: %s - %s lecciones", modulo.titulo, lecciones.count())'
    ),
    (
        'print(f"  📝 Evaluaciones: {evaluaciones.count()}")',
        'logger.debug("  Evaluaciones: %s", evaluaciones.count())'
    ),
]

print("\n[2] Aplicando reemplazos:")
n_aplicados = 0
for viejo, nuevo in reemplazos:
    if viejo in content:
        content = content.replace(viejo, nuevo)
        n_aplicados += 1
        print(f"  [OK] reemplazado: {viejo[:60]}...")
    else:
        print(f"  [SKIP] no encontrado: {viejo[:60]}...")

# ── 4. Reemplazo generico para prints restantes ─────────────────
# Cualquier print(...) que quede se reemplaza por logger.debug(...)
prints_restantes = re.findall(r'print\s*\(', content)
if prints_restantes:
    print(f"\n[3] Quedan {len(prints_restantes)} print() genericos, reemplazando por logger.debug()")
    # Reemplazo simple: print( -> logger.debug(
    content = re.sub(r'\bprint\s*\(', 'logger.debug(', content)
    print("[OK] reemplazados todos los print() restantes")

# ── 5. Guardar ──────────────────────────────────────────────────
if content == original:
    print("\n[SKIP] Sin cambios")
    sys.exit(0)

ARCHIVO.write_text(content, encoding="utf-8")
print(f"\n[OK] Guardado {ARCHIVO} ({ARCHIVO.stat().st_size} bytes)")

# ── 6. Verificar compilacion ────────────────────────────────────
print("\n[4] Verificando compilacion:")
import subprocess
r = subprocess.run(
    [sys.executable, "-m", "py_compile", str(ARCHIVO)],
    capture_output=True, text=True
)
if r.returncode == 0:
    print("  [OK] compila")
else:
    print(f"  [FAIL] {r.stderr}")
    sys.exit(1)

# ── 7. Verificar manage.py check ───────────────────────────────
print("\n[5] Verificando manage.py check:")
r = subprocess.run(
    [sys.executable, "manage.py", "check"],
    capture_output=True, text=True
)
if r.returncode == 0:
    print("  [OK] manage.py check pasa")
else:
    print(f"  [FAIL] {r.stdout}")
    sys.exit(1)

print()
print("=" * 78)
print("*** FIX COMPLETO ***")
print("=" * 78)