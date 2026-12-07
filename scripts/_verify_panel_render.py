"""_verify_panel_render.py - Verificacion final del panel /estudiante/"""
import sys, os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django; django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
U = get_user_model()

u, _ = U.objects.get_or_create(username="verify_panel_final", defaults={"is_active": True})
u.set_password("T1234!"); u.save()

try:
    c = Client()
    assert c.login(username="verify_panel_final", password="T1234!"), "login fallo"
    r = c.get("/estudiante/")
    html = r.content.decode("utf-8", errors="replace")
    print("status:", r.status_code); print()
    if r.status_code != 200:
        print(f"[FAIL] Status {r.status_code}"); sys.exit(1)

    checks = {
        "Módulo (con tilde)":              "Módulo" in html,
        "modulos (sin tilde) NO":          "modulos" not in html,
        "Cómo leer":                       "Cómo leer tus" in html,
        "estas inscrito NO":               "estas inscrito" not in html,
        "Inscribete NO":                   "Inscribete" not in html,
        "Comprension NO":                  "Comprension" not in html,
        "lo demas NO":                     "lo demas" not in html,
        "es una guia NO":                  "es una guia" not in html,
        "Veras NO":                        "Veras" not in html,
        "Revisalo NO":                     "Revisalo" not in html,
        "conseguir mas NO":                "conseguir mas" not in html,
        "Suman a tu progreso":             "Suman a tu progreso" in html,
        "Aprobarla desbloquea":            "Aprobarla desbloquea" in html,
        "tus logros desbloqueados":        "tus logros desbloqueados" in html,
        "Este es tu centro":               "Este es tu <strong>centro de progreso</strong>" in html,
        "Se pueden descargar":             "Se pueden descargar en PDF" in html,
        "Sube con la practica":            "Sube con la práctica" in html,
        "Con 10 minutos al dia":           "Con 10 minutos al día" in html,
        "te hace subir en el ranking":     "te hace subir en el ranking" in html,
        "Ya tienes un certificado":        "Ya tienes <strong>un certificado</strong>" in html,
        "Verás aquí las evaluaciones":     "Verás aquí las <em>evaluaciones disponibles</em>" in html,
        "B2… (no B2...)":                  "B2…" in html and "B2..." not in html,
    }
    fails = 0
    for k, v in checks.items():
        print(("[OK]  " if v else "[FAIL]"), k)
        if not v: fails += 1
    print()
    print("RESULTADO:", "COMPLETA" if fails == 0 else f"{fails} FALLOS")
finally:
    u.delete()