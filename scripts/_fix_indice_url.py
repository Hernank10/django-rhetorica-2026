from pathlib import Path

p = Path("core/templates/core/lectura/indice.html")
print(f"[1] Archivo: {p} ({p.stat().st_size} bytes)")

c = p.read_text(encoding="utf-8")

# Buscar todas las apariciones
import re
urls = re.findall(r"{%\s*url\s+'([^']+)'", c)
print(f"[2] URLs actuales: {urls}")

# Reemplazar solo la que no tiene namespace
antes = c.count("{% url 'guia_certificados' %}")
if antes == 0:
    print("[SKIP] Ya no hay 'guia_certificados' sin namespace")
else:
    c = c.replace("{% url 'guia_certificados' %}", "{% url 'lectura:guia_certificados' %}")
    p.write_text(c, encoding="utf-8")
    print(f"[OK] Reemplazadas {antes} ocurrencia(s)")

# Verificar
urls_despues = re.findall(r"{%\s*url\s+'([^']+)'", c)
print(f"[3] URLs despues: {urls_despues}")

# Probar
import os, sys
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model

U = get_user_model()
u, _ = U.objects.get_or_create(
    username="test_fix_ns",
    defaults={"is_active": True}
)
u.set_password("Test1234!")
u.save()

cl = Client()
cl.login(username="test_fix_ns", password="Test1234!")

print("\n[4] Probando rutas:")
r1 = cl.get("/lectura/")
print(f"    /lectura/                 -> {r1.status_code}")

r2 = cl.get("/lectura/guia-certificados/")
print(f"    /lectura/guia-certificados/ -> {r2.status_code}")

u.delete()

print()
print("=" * 60)
if r1.status_code == 200 and r2.status_code == 200:
    print("*** FIX COMPLETO ***")
else:
    print("*** AUN FALLA ***")
print("=" * 60)