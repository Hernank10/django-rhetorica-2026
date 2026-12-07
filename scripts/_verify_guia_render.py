"""_verify_guia_render.py - verificacion final del render"""
import sys, os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
U = get_user_model()

u, _ = U.objects.get_or_create(username="verify_guia_final", defaults={"is_active": True})
u.set_password("T1234!"); u.save()

try:
    c = Client()
    assert c.login(username="verify_guia_final", password="T1234!"), "login fallo"
    r = c.get("/lectura/guia-certificados/")
    html = r.content.decode("utf-8", errors="replace")
    print("status:", r.status_code); print()

    checks = {
        "Breadcrumb 'Guía' (con tilde)":     "Guía de certificados" in html,
        "Breadcrumb 'Guia' (sin tilde) NO":  "Guia de certificados" not in html,
        "H1 'Guía para obtener'":            "Guía para obtener certificados" in html,
        "H1 'Guia para obtener' NO":         "Guia para obtener" not in html,
        "'piloto' (no 'pilot')":             "piloto" in html and "de pilot" not in html,
        "el código está en la BD":           "el código está en la BD" in html,
        "no estás en grupo Estudiante":      "no estás en grupo Estudiante" in html,
        "¿Y si pierdo el PDF?":              "¿Y si pierdo el PDF?" in html,
        "¿Y si no estoy en grupo?":          "¿Y si no estoy en grupo Estudiante?" in html,
        "Sí, si hay varios tipos":           "Sí, si hay varios tipos" in html,
        'Sí todo es "sí"':                   'Sí todo es "sí"' in html,
        "v3.4.7 (no v3.4.6)":                "v3.4.7" in html and "v3.4.6" not in html,
    }
    fails = 0
    for k, v in checks.items():
        print(("[OK]  " if v else "[FAIL]"), k)
        if not v: fails += 1
    print()
    print("RESULTADO:", "COMPLETA" if fails == 0 else f"{fails} FALLOS")
finally:
    u.delete()