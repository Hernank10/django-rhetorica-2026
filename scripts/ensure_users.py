# scripts/ensure_users.py
# Garantiza que existan los usuarios que los fixtures necesitan como natural key.
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.contrib.auth import get_user_model

U = get_user_model()

USERS = [
    "admin01", "admin02", "admin03",
    "admin_pilot_01", "admin_pilot_02", "admin_pilot_03",
    "testadmin1", "testadmin2", "testadmin3",
    "testprofe01", "testprofe02", "testprofe03",
    "testest001", "testest002", "testest003",
]

creados = 0
for username in USERS:
    obj, created = U.objects.get_or_create(
        username=username,
        defaults={
            "email": f"{username}@rhetorica.local",
            "is_staff": username.startswith(("admin", "testadmin", "testprofe")),
            "is_superuser": username.startswith(("admin", "testadmin")),
        },
    )
    if created:
        obj.set_password("Test1234!")
        obj.save()
        creados += 1
        print(f"[OK] Creado {username}")
    else:
        print(f"[SKIP] {username} ya existe")

print(f"[OK] Total creados: {creados} / {len(USERS)}")