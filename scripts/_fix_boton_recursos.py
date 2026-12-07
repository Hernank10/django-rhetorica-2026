"""Reinserta el boton 'Ver mis cursos' con el name correcto: estudiante:cursos."""
import sys
from pathlib import Path

TPL = Path("core/templates/core/recursos/lista.html")
ID_TARJETA = "tarjeta-como-usar-recursos"

print("=" * 78)
print("FIX: reinsertar boton 'Ver mis cursos' con name correcto")
print("=" * 78)

content = TPL.read_text(encoding="utf-8")

if ID_TARJETA not in content:
    print(f"[FAIL] No se encuentra la tarjeta '{ID_TARJETA}' en {TPL.name}")
    print("       Ejecuta primero _add_tarjeta_recursos.py")
    sys.exit(1)

# Verificar si el boton ya existe (idempotencia)
if "estudiante:cursos" in content or "Ver mis cursos" in content:
    print("[SKIP] El boton 'Ver mis cursos' ya existe")
    sys.exit(0)

# Reinsertar el boton con el name correcto
# Buscamos el <div class="d-flex gap-2 flex-wrap"> dentro de la tarjeta
boton = '''                <a href="{% url 'estudiante:cursos' %}" class="btn btn-sm btn-primary">
                    <i class="fas fa-graduation-cap"></i> Ver mis cursos
                </a>
'''

# Estrategia: buscar el div de botones y anadir el primer boton
marker = '<div class="d-flex gap-2 flex-wrap">'
pos = content.find(marker)
if pos == -1:
    print(f"[FAIL] No se encontro '{marker}' dentro de la tarjeta")
    sys.exit(1)

# Insertar despues del marker
pos_fin = pos + len(marker)
content = content[:pos_fin] + "\n" + boton + content[pos_fin:]

TPL.write_text(content, encoding="utf-8")
print(f"\n[OK] Boton reinsertado con {{% url 'estudiante:cursos' %}}")
print(f"    Nuevo tamano: {len(content)} bytes")

# Verificar con manage.py check
print("\n[1] Verificando manage.py check:")
import subprocess
r = subprocess.run(
    [sys.executable, "manage.py", "check"],
    capture_output=True, text=True
)
if r.returncode == 0:
    print("    [OK] manage.py check pasa")
else:
    print(f"    [FAIL] {r.stdout}")
    sys.exit(1)

# Verificar render con test client
print("\n[2] Verificando /recursos/ con test client:")
import os
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()

u, _ = User.objects.get_or_create(
    username="test_recursos_fix",
    defaults={"email": "t@t.local", "is_active": True}
)
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_recursos_fix", password="Test1234!")

r = c.get("/recursos/")
print(f"    /recursos/ -> {r.status_code}")

if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    checks = {
        "tarjeta-como-usar-recursos": "tarjeta-como-usar-recursos" in html,
        "boton Ver mis cursos": "Ver mis cursos" in html,
        "enlace estudiante:cursos": "/estudiante/cursos/" in html,
        "boton Explorar tecnicas": "Explorar técnicas" in html,
    }
    for check, resultado in checks.items():
        print(f"    [{'OK' if resultado else 'FAIL'}] {check}")

u.delete()

print()
print("=" * 78)
print("*** BOTON REINSERTADO ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/recursos/")