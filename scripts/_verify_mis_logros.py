"""_verify_mis_logros.py - Verificacion final /estudiante/logros/"""
import sys, os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django; django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
U = get_user_model()
u, _ = U.objects.get_or_create(username="verify_logros_final", defaults={"is_active": True})
u.set_password("T1234!"); u.save()

try:
    c = Client(); assert c.login(username="verify_logros_final", password="T1234!"), "login fallo"
    r = c.get("/estudiante/logros/")
    html = r.content.decode("utf-8", errors="replace")
    print("status:", r.status_code); print()
    if r.status_code != 200:
        print(f"[FAIL] Status {r.status_code}"); sys.exit(1)

    checks = {
        # Ortográficos
        "posición en el ranking":  "posición en el" in html,
        "Cuántos más logros":      "Cuántos más logros" in html,
        "más arriba estarás":      "más arriba estarás" in html,
        "Posición global":         "Posición global" in html,
        "Cómo ganar puntos":       "Cómo ganar puntos" in html,
        "más rápido":              "más rápido" in html,
        "repasándolas":            "repasándolas" in html,
        "automáticamente":         "automáticamente" in html,
        "clasificación":           "clasificación" in html,
        # Datos armonizados
        "hasta 100 pts (no 900)":  "hasta 100 pts" in html and "hasta 900 pts" not in html,
        "badge C1=50":             ">50</span>" in html,
        "badge C2=100":            ">100</span>" in html,
        # Controles: NO deben aparecer
        "NO 'posicion'":           "posicion" not in html.replace("posición", ""),
        "NO 'Cuantos mas'":        "Cuantos mas" not in html,
        "NO 'mas arriba'":         "mas arriba" not in html,
        "NO 'automaticamente'":    "automaticamente" not in html,
        "NO 'clasificacion'":      "clasificacion" not in html,
        "total 6 MCER (no 26)":       "0 / 6" in html and "0 / 26" not in html,
        "tabla: (10 -> 100)":         "Cada uno otorga puntos (10 → 100)" in html,
        "NO aparece Logro 01":        "Logro 01" not in html,
        "NO aparece icon_1.svg":      "icon_1.svg" not in html,
    }
    fails = 0
    for k, v in checks.items():
        print(("[OK]  " if v else "[FAIL]"), k)
        if not v: fails += 1
    print()
    print("RESULTADO:", "COMPLETA" if fails == 0 else f"{fails} FALLOS")
finally:
    u.delete()