"""
REPARADOR: arregla urls_lectura.py tras el NameError de views_lectura.

Detecta el patron de import y aplica el fix correcto:
  - Si importa el modulo (from core import views_lectura) → no hace nada
  - Si importa funciones (from core.views_lectura import ...) → cambia
    views_lectura.guia_certificados por guia_certificados y anade al import
  - Si no importa nada → anade from core import views_lectura
"""
import re
import subprocess
import sys
from pathlib import Path

URLS = Path("core/urls_lectura.py")

print("=" * 78)
print("REPARADOR: urls_lectura.py")
print("=" * 78)

content = URLS.read_text(encoding="utf-8")
lines = content.split("\n")

# ── 1. Detectar patron de import ─────────────────────────────────
print("\n[1] Analizando imports actuales:")
tiene_modulo = False
tiene_funciones = False
import_funciones_linea = None

for i, line in enumerate(lines):
    stripped = line.strip()
    if stripped.startswith("#"):
        continue
    # from core import views_lectura  /  from . import views_lectura
    if re.match(r"^from\s+(\.|core)\s+import\s+views_lectura", stripped):
        tiene_modulo = True
        print(f"    Linea {i+1}: {stripped}")
    # from core.views_lectura import indice, texto_detalle, ...
    if re.match(r"^from\s+(\.|core)\.views_lectura\s+import", stripped):
        tiene_funciones = True
        import_funciones_linea = i
        print(f"    Linea {i+1}: {stripped}")

if not tiene_modulo and not tiene_funciones:
    print("    (ningun import de views_lectura detectado)")

# ── 2. Verificar si la linea de ruta usa views_lectura.guia_certificados
print("\n[2] Verificando linea de la ruta:")
linea_ruta_idx = None
for i, line in enumerate(lines):
    if "guia_certificados" in line and "path(" in line:
        linea_ruta_idx = i
        print(f"    Linea {i+1}: {line.strip()}")
        break

if linea_ruta_idx is None:
    print("    [FAIL] No se encontro la linea de la ruta guia-certificados/")
    sys.exit(1)

linea_ruta = lines[linea_ruta_idx]
usa_modulo = "views_lectura.guia_certificados" in linea_ruta
usa_funcion = re.search(r'["\']guia_certificados["\']', linea_ruta) and not usa_modulo

print(f"    Usa modulo:    {usa_modulo}")
print(f"    Usa funcion:   {usa_funcion}")

# ── 3. Aplicar fix ───────────────────────────────────────────────
print("\n[3] Aplicando fix:")

if usa_modulo and not tiene_modulo:
    # Caso A: usa views_lectura.guia_certificados pero no importa el modulo
    if tiene_funciones:
        # Tiene from core.views_lectura import indice, ...
        # Estrategia: cambiar views_lectura.guia_certificados por guia_certificados
        # y anadir guia_certificados al import existente
        lines[linea_ruta_idx] = linea_ruta.replace(
            "views_lectura.guia_certificados", "guia_certificados"
        )
        # Anadir al import existente
        old_import = lines[import_funciones_linea]
        if "guia_certificados" not in old_import:
            lines[import_funciones_linea] = old_import.rstrip() + ", guia_certificados"
        print(f"    [OK] Cambiado a 'guia_certificados' y anadido al import existente")
    else:
        # No tiene ningun import: anadir 'from core import views_lectura'
        # Buscar donde insertar (despues de los imports existentes)
        insert_at = 0
        for i, line in enumerate(lines):
            if line.strip().startswith(("from ", "import ")):
                insert_at = i + 1
        lines.insert(insert_at, "from core import views_lectura")
        print(f"    [OK] Anadido 'from core import views_lectura' en linea {insert_at+1}")

elif usa_funcion and not tiene_modulo and not tiene_funciones:
    # Caso B: usa guia_certificados directamente pero no lo importa
    insert_at = 0
    for i, line in enumerate(lines):
        if line.strip().startswith(("from ", "import ")):
            insert_at = i + 1
    lines.insert(insert_at, "from core.views_lectura import guia_certificados")
    print(f"    [OK] Anadido 'from core.views_lectura import guia_certificados' en linea {insert_at+1}")

elif usa_funcion and tiene_funciones:
    # Caso C: usa guia_certificados y ya hay import de funciones
    if "guia_certificados" not in lines[import_funciones_linea]:
        lines[import_funciones_linea] = lines[import_funciones_linea].rstrip() + ", guia_certificados"
        print(f"    [OK] Anadido 'guia_certificados' al import existente")

elif tiene_modulo:
    print(f"    [OK] Ya importa views_lectura, no requiere fix")

else:
    print(f"    [WARN] Caso no previsto — revisar manualmente")
    sys.exit(1)

URLS.write_text("\n".join(lines), encoding="utf-8")

# ── 4. Verificar compilacion ─────────────────────────────────────
print("\n[4] Verificando compilacion:")
r = subprocess.run(
    [sys.executable, "-m", "py_compile", str(URLS)],
    capture_output=True, text=True
)
if r.returncode == 0:
    print(f"    [OK] urls_lectura.py compila")
else:
    print(f"    [FAIL] Error de compilacion:")
    print(r.stderr)
    sys.exit(1)

# ── 5. Verificar manage.py check ────────────────────────────────
print("\n[5] Verificando manage.py check:")
r = subprocess.run(
    [sys.executable, "manage.py", "check"],
    capture_output=True, text=True
)
if r.returncode == 0:
    print(f"    [OK] manage.py check pasa")
    if r.stdout.strip():
        for line in r.stdout.strip().split("\n"):
            print(f"    {line}")
else:
    print(f"    [FAIL] manage.py check falla:")
    print(r.stdout)
    print(r.stderr)
    sys.exit(1)

# ── 6. Resumen ───────────────────────────────────────────────────
print("\n" + "=" * 78)
print("*** REPARACION COMPLETA ***")
print("=" * 78)
print()
print("  SIGUIENTE PASO:")
print("    E:\\PythonPortable_Django5\\python.exe manage.py runserver")
print()
print("  LUEGO ABRE:")
print("    http://127.0.0.1:8000/lectura/")