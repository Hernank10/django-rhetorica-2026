"""_verify_flashcards_completo.py - Variables resueltas + MCER completo"""
import sys, os, re
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
U = get_user_model()
u, _ = U.objects.get_or_create(username="verify_full", defaults={"is_active": True})
u.set_password("T1234!"); u.save()

MCER = ["A1", "A2", "B1", "B2", "C1", "C2"]

try:
    c = Client(); c.login(username="verify_full", password="T1234!")
    r = c.get("/lectura/flashcards/")
    html = r.content.decode("utf-8", errors="replace")
    print("status:", r.status_code); print()

    checks = {
        # Variables resueltas
        "Título del card resuelto (Encontrar la idea...)":
            "Encontrar la idea principal" in html,
        "NO <h3> vacío":
            '<h3 class="card-title mb-3"></h3>' not in html,
        "Número #1 visible":
            ("#1<" in html) or (">#1<" in html),
        "NO >#< vacío":
            ">#<" not in html,
        "Nivel A1 visible":
            "A1" in html,
        "Teoría visible (idea principal)":
            "idea principal" in html.lower(),
        "Regla visible":
            "regla" in html.lower() or "La idea principal" in html,
        # Variables rotas ya no están en el fuente
        "NO quedan {{ técnica.}}":
            "{ técnica." not in html and "{{ técnica." not in html,
        # MCER completo (todas aparecen en el HTML, sea como opción de select o link)
        "MCER A1 presente": "A1" in html,
        "MCER A2 presente": "A2" in html,
        "MCER B1 presente": "B1" in html,
        "MCER B2 presente": "B2" in html,
        "MCER C1 presente": "C1" in html,
        "MCER C2 presente": "C2" in html,
    }
    fails = 0
    for k, v in checks.items():
        print(("[OK]  " if v else "[FAIL]"), k)
        if not v: fails += 1
    print()
    print("RESULTADO:", "COMPLETA" if fails == 0 else f"{fails} FALLOS")
finally:
    u.delete()