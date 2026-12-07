"""_verify_certificados.py - Verificacion final /estudiante/certificados/"""
import sys, os
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
U = get_user_model()
u, _ = U.objects.get_or_create(username="verify_cert_final", defaults={"is_active": True})
u.set_password("T1234!"); u.save()

try:
    c = Client(); assert c.login(username="verify_cert_final", password="T1234!"), "login fallo"
    r = c.get("/estudiante/certificados/")
    html = r.content.decode("utf-8", errors="replace")
    print("status:", r.status_code); print()
    if r.status_code != 200:
        print(f"[FAIL] Status {r.status_code}"); sys.exit(1)

    checks = {
        "solucion de problemas":       "solucion de problemas" not in html,
        "solución de problemas":       "solución de problemas" in html,
        "Módulo (sin mojibake)":       "Módulo" in html and "MÃ³dulo" not in html,
        "Certificación básico":        "Certificación básico" in html,
        "Certificación basico NO":     "Certificación basico" not in html,
        "Básico (badge id=5/55)":      "Básico" in html,
        "Badge vacio NO":              ">Capfirst<" not in html,
        "Certificación 01 NO":         "Certificación 01" not in html,
        "Certificación 45 NO":         "Certificación 45" not in html,
        "Iniciación a la Retórica":    "Iniciación a la Retórica" in html,
        "Comprensión Lectora":         "Comprensión Lectora" in html,
        "Recorrido MCER A1-C2":        "Recorrido MCER A1-C2" in html,
        "Lectura + Flashcards":        "Lectura + Flashcards" in html,
    }
    fails = 0
    for k, v in checks.items():
        print(("[OK]  " if v else "[FAIL]"), k)
        if not v: fails += 1
    print()
    print("RESULTADO:", "COMPLETA" if fails == 0 else f"{fails} FALLOS")
finally:
    u.delete()