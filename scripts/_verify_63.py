"""_verify_63.py - Verifica que /estudiante/certificados/ sigue mostrando las legitimas"""
import sys, os
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

from django.test import Client
from django.contrib.auth import get_user_model

U = get_user_model()
u, _ = U.objects.get_or_create(username="verify_63", defaults={"is_active": True})
u.set_password("T1234!"); u.save()
try:
    c = Client(); c.login(username="verify_63", password="T1234!")
    r = c.get("/estudiante/certificados/")
    html = r.content.decode("utf-8", errors="replace")
    print(f"status: {r.status_code}")
    print(f"[{'OK' if 'Certificación 01' not in html else 'FAIL'}] No aparece Certificación 01")
    print(f"[{'OK' if 'Certificación 45' not in html else 'FAIL'}] No aparece Certificación 45")
    print(f"[{'OK' if 'Iniciación a la Retórica' in html else 'FAIL'}] Sigue Iniciación a la Retórica")
    print(f"[{'OK' if 'Recorrido MCER' in html else 'FAIL'}] Sigue Recorrido MCER")
finally:
    u.delete()