"""_verify_mis_evaluaciones.py - Verificacion final /estudiante/evaluaciones/"""
import sys, os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django; django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
U = get_user_model()
u, _ = U.objects.get_or_create(username="verify_eval_final", defaults={"is_active": True})
u.set_password("T1234!"); u.save()

try:
    c = Client(); assert c.login(username="verify_eval_final", password="T1234!"), "login fallo"
    r = c.get("/estudiante/evaluaciones/")
    html = r.content.decode("utf-8", errors="replace")
    print("status:", r.status_code); print()
    if r.status_code != 200:
        print(f"[FAIL] Status {r.status_code}"); sys.exit(1)

    checks = {
        "cierran cada módulo":         __import__("re").search(r"cierran\s+cada\s+m[oó]dulo", html) is not None,
        "que estás inscrito":          "que estás inscrito" in html,
        "aún no has hecho":            "aún no has hecho" in html,
        "Cómo aprovechar":             "Cómo aprovechar" in html,
        "el módulo primero":           "el módulo primero" in html,
        "practica con los ejercicios": "practica con los ejercicios" in html,
        "dice qué concepto":           "dice qué concepto" in html,
        "no estás inscrito":           "no estás inscrito" in html,
        "ningún curso":                "ningún curso" in html,
        "Cómo obtener, verificar":     "Cómo obtener, verificar" in html,
        "NO 'Como obtener'":           "Como obtener" not in html,
        "NO 'estas inscrito'":         "estas inscrito" not in html,
        "NO 'aun no has hecho'":       "aun no has hecho" not in html,
        "NO 'práctica con los':":      "práctica con los" not in html,
        "NO 'ningun curso'":           "ningun curso" not in html,
    }
    fails = 0
    for k, v in checks.items():
        print(("[OK]  " if v else "[FAIL]"), k)
        if not v: fails += 1
    print()
    print("RESULTADO:", "COMPLETA" if fails == 0 else f"{fails} FALLOS")
finally:
    u.delete()