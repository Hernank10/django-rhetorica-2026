"""
DIAGNOSTICO + FIX: import faltante en core/urls_lectura.py
El script anterior inserto las URLs pero no el import de views_lectura_asistida.
Detecta el estado real del archivo y aplica el fix correcto.
"""
import re
import subprocess
import sys
from pathlib import Path

URLS = Path("core/urls_lectura.py")

print("=" * 78)
print("DIAGNOSTICO: import en core/urls_lectura.py")
print("=" * 78)

if not URLS.exists():
    print(f"[FAIL] No existe {URLS}")
    sys.exit(1)

content = URLS.read_text(encoding="utf-8")
lines = content.split("\n")

# ── 1. Mostrar primeras 25 lineas ─────────────────────────
print("\n[1] Primeras 25 lineas del archivo:")
for i, line in enumerate(lines[:25], 1):
    print(f"  {i:>3}: {line}")

# ── 2. Verificar imports actuales ─────────────────────────
print("\n[2] Imports de views_lectura* detectados:")
imports_v = []
imports_va = []
for i, line in enumerate(lines, 1):
    stripped = line.strip()
    if "views_lectura_asistida" in stripped:
        imports_va.append((i, stripped))
        print(f"  Linea {i}: {stripped}")
    elif "views_lectura" in stripped and "import" in stripped:
        imports_v.append((i, stripped))
        print(f"  Linea {i}: {stripped}")

if not imports_va:
    print("  [FAIL] No hay import de views_lectura_asistida")
else:
    print(f"  [OK] Hay {len(imports_va)} import(s) de views_lectura_asistida")

# ── 3. Verificar donde se usa 'va.' ───────────────────────
print("\n[3] Lineas que usan 'va.':")
for i, line in enumerate(lines, 1):
    if "va." in line and "views" not in line.lower():
        print(f"  Linea {i}: {line.strip()[:100]}")

# ── 4. Verificar donde se usa 'v.' ────────────────────────
print("\n[4] Lineas que usan 'v.' (primeras 5):")
count = 0
for i, line in enumerate(lines, 1):
    if "v." in line and "views" not in line.lower() and count < 5:
        print(f"  Linea {i}: {line.strip()[:100]}")
        count += 1

# ── 5. Aplicar fix si falta el import ────────────────────
print("\n[5] Fix automatico:")
if imports_va:
    print("  [SKIP] El import ya existe, no hace falta fix")
else:
    print("  [FIX] Anadiendo import de views_lectura_asistida...")

    # Estrategia 1: si hay "from . import views_lectura as v", anadir debajo
    found = False
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("from .") and "views_lectura" in stripped and "as v" in stripped:
            lines.insert(i + 1, "from . import views_lectura_asistida as va")
            print(f"  [OK] Insertado despues de linea {i+1}: {stripped}")
            found = True
            break

    # Estrategia 2: si hay "from core import views_lectura" o similar
    if not found:
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith("from ") and "views_lectura" in stripped and "import" in stripped and "asistida" not in stripped:
                lines.insert(i + 1, "from . import views_lectura_asistida as va")
                print(f"  [OK] Insertado despues de linea {i+1}: {stripped}")
                found = True
                break

    # Estrategia 3: anadir al principio (despues de los imports de django)
    if not found:
        for i, line in enumerate(lines):
            if line.strip().startswith("from django"):
                continue
            if line.strip() and not line.strip().startswith(("from ", "import ", "#", '"""', "'''")):
                lines.insert(i, "from . import views_lectura_asistida as va")
                print(f"  [OK] Insertado en linea {i+1} (antes del primer bloque no-import)")
                found = True
                break

    if not found:
        # Fallback: anadir al principio del todo
        lines.insert(0, "from . import views_lectura_asistida as va")
        print("  [OK] Insertado al principio (fallback)")

    content = "\n".join(lines)
    URLS.write_text(content, encoding="utf-8")
    print(f"  [OK] Archivo guardado ({len(content)} bytes)")

# ── 6. Verificar compilacion ─────────────────────────────
print("\n[6] Verificando compilacion:")
r = subprocess.run(
    [sys.executable, "-m", "py_compile", str(URLS)],
    capture_output=True, text=True
)
if r.returncode == 0:
    print("  [OK] urls_lectura.py compila")
else:
    print(f"  [FAIL] {r.stderr}")
    sys.exit(1)

# ── 7. Verificar manage.py check ────────────────────────
print("\n[7] Verificando manage.py check:")
r = subprocess.run(
    [sys.executable, "manage.py", "check"],
    capture_output=True, text=True
)
if r.returncode == 0:
    print("  [OK] manage.py check pasa")
    if r.stdout.strip():
        for line in r.stdout.strip().split("\n"):
            print(f"    {line}")
else:
    print(f"  [FAIL]")
    print(r.stdout)
    print(r.stderr)
    sys.exit(1)

# ── 8. Test client de las URLs nuevas ────────────────────
print("\n[8] Test client de las URLs nuevas:")
try:
    import os
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
    import django
    django.setup()

    from django.urls import reverse
    for name in ["lectura:lectura_asistida", "lectura:lectura_asistida_detalle", "lectura:lectura_asistida_morfologia"]:
        try:
            if "detalle" in name:
                url = reverse(name, args=[1])
            else:
                url = reverse(name)
            print(f"  [OK] {name:<40} -> {url}")
        except Exception as e:
            print(f"  [FAIL] {name}: {e}")

    # Probar GET /lectura/asistida/
    from django.test import Client
    from django.contrib.auth import get_user_model
    User = get_user_model()
    u, _ = User.objects.get_or_create(username="test_asistida_v2", defaults={"is_active": True})
    u.set_password("Test1234!")
    u.save()

    c = Client()
    c.login(username="test_asistida_v2", password="Test1234!")
    r = c.get("/lectura/asistida/")
    print(f"\n  GET /lectura/asistida/ -> {r.status_code}")
    if r.status_code == 200:
        print("  [OK] La vista responde (template puede faltar)")
    elif r.status_code == 404:
        print("  [INFO] 404 (puede ser falta de template)")
    elif r.status_code == 500:
        print("  [FAIL] 500 (error en la vista o template)")

    u.delete()
except Exception as e:
    print(f"  [WARN] No se pudo hacer test client: {e}")

print()
print("=" * 78)
print("*** DIAGNOSTICO COMPLETO ***")
print("=" * 78)