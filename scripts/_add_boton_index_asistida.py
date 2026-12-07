"""
FIX: anade boton 'Abrir lectura asistida' a la tarjeta de core/index.html.
La tarjeta existe pero no tiene href. Idempotente.
"""
import os
import re
import sys
import subprocess
from pathlib import Path

TPL = Path("core/templates/core/index.html")
MARCADOR = "Lectura asistida"
HREF_MARCADOR = "lectura:lectura_asistida"

print("=" * 78)
print("FIX: boton 'Abrir lectura asistida' en core/index.html")
print("=" * 78)

if not TPL.exists():
    print(f"[FAIL] No existe {TPL}")
    sys.exit(1)

content = TPL.read_text(encoding="utf-8")
print(f"\n[1] Template: {TPL}")
print(f"    Tamano: {len(content)} bytes")

# ── 2. Idempotencia ──────────────────────────────────────────
if HREF_MARCADOR in content:
    print(f"\n[2] [SKIP] Ya hay un enlace a {HREF_MARCADOR}")
    sys.exit(0)

# ── 3. Localizar la seccion de "Lectura asistida" ────────────
print(f"\n[2] Buscando '{MARCADOR}'...")

# Encontrar la posicion del h5 que contiene "Lectura asistida"
patron = re.compile(
    r'<h5[^>]*>[^<]*' + re.escape(MARCADOR) + r'[^<]*</h5>',
    re.DOTALL,
)
m = patron.search(content)
if not m:
    print(f"    [FAIL] No se encontro el h5 con '{MARCADOR}'")
    # Fallback: buscar el texto suelto
    idx = content.find(MARCADOR)
    if idx == -1:
        print(f"    [FAIL] '{MARCADOR}' no aparece en el template")
        sys.exit(1)
    print(f"    [WARN] Usando fallback en posicion {idx}")
    pos_inicio = idx
else:
    pos_inicio = m.end()
    print(f"    [OK] Encontrado en posicion {m.start()}-{m.end()}")

# ── 4. Buscar el cierre </p> mas cercano despues ────────────
print(f"\n[3] Buscando cierre de parrafo...")
cierre = content.find("</p>", pos_inicio)
if cierre == -1:
    print(f"    [FAIL] No se encontro </p> despues de '{MARCADOR}'")
    sys.exit(1)

pos_fin = cierre + len("</p>")
print(f"    [OK] Cierre </p> en posicion {cierre}-{pos_fin}")

# ── 5. Construir el boton ───────────────────────────────────
boton = '''

            <a href="{% url 'lectura:lectura_asistida' %}" class="btn btn-sm btn-primary mt-2">
                <i class="fas fa-headphones"></i> Abrir lectura asistida
            </a>'''

# ── 6. Insertar ─────────────────────────────────────────────
nuevo = content[:pos_fin] + boton + content[pos_fin:]
TPL.write_text(nuevo, encoding="utf-8")

print(f"\n[4] [OK] Boton insertado")
print(f"    Nuevo tamano: {len(nuevo)} bytes")
print(f"    Contexto insertado:")
# Mostrar 3 lineas alrededor
inicio_ctx = max(0, pos_fin - 200)
for line in nuevo[inicio_ctx:pos_fin + 200].split("\n"):
    print(f"      {line}")

# ── 7. Verificar manage.py check ───────────────────────────
print(f"\n[5] Verificando manage.py check:")
r = subprocess.run([sys.executable, "manage.py", "check"], capture_output=True, text=True)
if r.returncode != 0:
    print(f"    [FAIL] {r.stdout}")
    sys.exit(1)
print("    [OK] pasa")

# ── 8. Test client: verificar que el boton aparece y la URL resuelve
print(f"\n[6] Test client /:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_index_btn", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_index_btn", password="Test1234!")

# GET /
r = c.get("/")
print(f"    GET / -> {r.status_code}")
if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    # Verificar que aparece el boton
    if "Abrir lectura asistida" in html:
        print(f"    [OK] Boton 'Abrir lectura asistida' presente")
    else:
        print(f"    [WARN] Boton no visible en HTML (puede ser que el template no se use para /)")

    # Verificar el href
    if "/lectura/asistida/" in html:
        print(f"    [OK] Enlace /lectura/asistida/ presente")
    else:
        print(f"    [WARN] Enlace /lectura/asistida/ no encontrado")

    # Contar apariciones
    n_botones = html.count("Abrir lectura asistida")
    print(f"    Botones 'Abrir lectura asistida': {n_botones}")

# Verificar que la URL destino funciona
r2 = c.get("/lectura/asistida/")
print(f"    GET /lectura/asistida/ -> {r2.status_code}")

u.delete()

print()
print("=" * 78)
print("*** BOTON ANIADIDO ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/")
print("Busca la tarjeta 'Lectura asistida' y pulsa el nuevo boton.")