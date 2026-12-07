"""_verify_61b.py - Verifica el enlace 'Ver todas' cuando hay >6 tecnicas"""
import sys, os
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from core.models import TecnicaLinguistica

U = get_user_model()
u, _ = U.objects.get_or_create(username="verify_61b", defaults={"is_active": True})
u.set_password("T1234!"); u.save()

try:
    c = Client(); c.login(username="verify_61b", password="T1234!")
    r = c.get("/dashboard/")
    html = r.content.decode("utf-8", errors="replace")
    total = TecnicaLinguistica.objects.count()
    print(f"status: {r.status_code}")
    print(f"Total tecnicas DB: {total}")
    print(f"[{'OK' if '>6 tecnicas' in html or f'>{total}' in html else 'INFO'}] Enlace 'ver mas' visible")
    # Buscar la cadena exacta que el template genera en el if
    import re
    m = re.search(r'.{0,60}Ver[^<]{0,60}t[eé]cnicas.{0,20}', html)
    if m:
        print(f"  Match: {m.group(0)[:120]!r}")
    else:
        print(f"  [INFO] No se encontro bloque 'ver mas'")
finally:
    u.delete()