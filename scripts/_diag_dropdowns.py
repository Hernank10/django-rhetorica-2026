import sys, os
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.test import Client
from django.contrib.auth import get_user_model
U = get_user_model()
u, _ = U.objects.get_or_create(username="diag_drop", defaults={"is_active": True})
u.set_password("T1234!"); u.save()
try:
    c = Client(); c.login(username="diag_drop", password="T1234!")
    html = c.get("/redaccion/tecnicas/").content.decode("utf-8")
    import re
    for pat in [r".{0,80}oracion_simple.{0,80}", r".{0,80}parrafo_narrativo.{0,80}"]:
        print(f"\n--- {pat} ---")
        for m in re.finditer(pat, html):
            print(f"  {m.group(0)!r}")
finally:
    u.delete()