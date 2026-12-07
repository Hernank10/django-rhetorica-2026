"""_verify_redaccion_tecnicas.py - Verificacion /redaccion/tecnicas/"""
import sys, os
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
U = get_user_model()
u, _ = U.objects.get_or_create(username="verify_redaccion_final", defaults={"is_active": True})
u.set_password("T1234!"); u.save()

try:
    c = Client(); assert c.login(username="verify_redaccion_final", password="T1234!"), "login fallo"
    r = c.get("/redaccion/tecnicas/")
    html = r.content.decode("utf-8", errors="replace")
    print("status:", r.status_code); print()
    if r.status_code != 200:
        print(f"[FAIL] Status {r.status_code}"); sys.exit(1)

    checks = {
        "estructura sintáctica (RED-01)":        "estructura sintáctica" in html,
        "una oración, un párrafo (RED-02)":      "una oración, un párrafo" in html,
        "está organizado (RED-03)":              "está organizado" in html,
        "construcción (RED-04)":                 "construcción" in html,
        "PÁRRAFOS / Párrafos (RED-05)":          ("PÁRRAFOS" in html or "Párrafos" in html) and "PARRAFOS" not in html,
        "párrafos cortos (RED-06)":              "párrafos cortos" in html,
        "subordinación (RED-07)":                "subordinación avanzada" in html,
        "exposición (RED-08)":                   "exposición especializada" in html,
        "CÓMO USAR (RED-09)":                    "CÓMO USAR" in html or "Cómo usar" in html,
        "párrafos argumentativos (RED-10)":      "párrafos argumentativos" in html,
        "si estás empezando (RED-11)":           "si estás empezando" in html,
        "más complejas (RED-12)":                "más complejas" in html,
        "categoría (RED-13)":                    "dentro de su categoría" in html,
        "teoría y práctica (RED-14)":            "teoría y práctica" in html,
        "luego practica (RED-15)":               __import__("re").search(r"luego\s+practica\s+en el taller", html) is not None,
        "oración es unidad (RED-16)":            __import__("re").search(r"oraci[oó]n</strong>\s+es una unidad", html) is not None,
        "párrafo es unidad (RED-17)":            __import__("re").search(r"p[aá]rrafo</strong>\s+es una unidad", html) is not None,
        "evalúan morfosintácticamente (RED-18)": "evalúan" in html and "morfosintácticamente" in html,
        # Controles inversos
        "NO 'sintactica'":                       "sintactica" not in html,
        "NO 'construccion'":                     "construccion" not in html,
        "NO 'subordinacion'":                    "subordinacion" not in html,
        "NO 'exposicion'":                       "exposicion" not in html,
        "NO 'categoria' (sin tilde)":            "su categoria" not in html,
        "NO 'luego práctica'":                   "luego práctica" not in html,
    }
    fails = 0
    for k, v in checks.items():
        print(("[OK]  " if v else "[FAIL]"), k)
        if not v: fails += 1
    print()
    print("RESULTADO:", "COMPLETA" if fails == 0 else f"{fails} FALLOS")
finally:
    u.delete()