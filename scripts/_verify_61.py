"""_verify_61.py - Verifica que dashboard_estudiante pasa 'tecnica' al template"""
import sys, os
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from core.models import TecnicaLinguistica

U = get_user_model()
u, _ = U.objects.get_or_create(username="verify_61", defaults={"is_active": True})
u.set_password("T1234!"); u.save()

try:
    c = Client(); c.login(username="verify_61", password="T1234!")
    r = c.get("/dashboard/")
    print(f"status: {r.status_code}")
    html = r.content.decode("utf-8", errors="replace")

    if TecnicaLinguistica.objects.exists():
        t = TecnicaLinguistica.objects.first()
        print(f"Primera tecnica DB: {t.nombre!r}  categoria={t.categoria!r}")
        print(f"[{'OK' if t.nombre in html else 'FAIL'}] Nombre en HTML")
        print(f"[{'OK' if t.categoria in html else 'FAIL'}] Categoria en HTML")
    else:
        print("[SKIP] No hay tecnicas en DB")
finally:
    u.delete()