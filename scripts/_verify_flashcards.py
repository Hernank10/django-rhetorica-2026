"""_verify_flashcards.py - Verificacion final /lectura/flashcards/"""
import sys, os
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
U = get_user_model()
u, _ = U.objects.get_or_create(username="verify_flash_final", defaults={"is_active": True})
u.set_password("T1234!"); u.save()

try:
    c = Client(); assert c.login(username="verify_flash_final", password="T1234!"), "login fallo"
    r = c.get("/lectura/flashcards/")
    html = r.content.decode("utf-8", errors="replace")
    print("status:", r.status_code); print()
    if r.status_code != 200:
        print(f"[FAIL] Status {r.status_code}"); sys.exit(1)

    checks = {
        "Cómo funcionan (FLA-01)":           "Cómo funcionan las flashcards" in html,
        "Cómo leer tu estado (FLA-02)":      "Cómo leer tu estado actual" in html,
        "Cómo evoluciona (FLA-03)":          "Cómo evoluciona una carta" in html,
        "cuándo la calificas (FLA-04)":      __import__("re").search(r"cu[aá]ndo\s+la\s+calificas", html) is not None,
        "Qué es la carta (FLA-05)":          "Qué es la carta que ves" in html,
        "Por qué el catálogo (FLA-06)":      "Por qué el catálogo no es suficiente" in html,
        "Repetición espaciada (FLA-07)":     "Repetición espaciada" in html,
        "Útil para: (FLA-08)":               "Útil para:" in html,
        "Útil para contextualizar (FLA-09)": "Útil para contextualizar" in html,
        "Cola dinámica (FLA-10)":            "Cola dinámica" in html,
        "Localización (FLA-11)":             "Localización" in html,
        "calificación (FLA-12)":             "registra tu calificación" in html,
        "de más (FLA-13)":                   "se alargan de más" in html,
        "maratónicas (FLA-14)":              "sesiones maratónicas" in html,
        "estás aprendiendo (FLA-15)":        "que estás aprendiendo" in html,
        "sabías (FLA-16)":                   "Si no la sabías" in html,
        "volverás (FLA-17)":                 "volverás a verla hoy" in html,
        "verás mañana (FLA-18)":             "la verás mañana" in html,
        "hará el sistema (FLA-19)":          "hará el sistema" in html,
        "No la sabía (FLA-20)":              __import__("re").search(r"NO LA SAB[IÍ]A", html) is not None and __import__("re").search(r">\s*No la sabia\s*<", html) is None,
        "Volverá mañana (FLA-21)":           "Volverá mañana" in html,
        "La sabía (FLA-22)":                 __import__("re").search(r">\s*La sab[IÍ]A\s*<|LA SAB[IÍ]A", html) is not None and __import__("re").search(r">\s*La sabia\s*<", html) is None,
        "sabía / casi / no (FLA-23)":        "sabía / casi / no" in html,
        "La sabía (FLA-24)":                 'siempre "La sabía"' in html,
        "verás 100+ (FLA-25)":               "verás 100+ vencidas" in html,
        "te agobiará (FLA-26)":              "te agobiará" in html,
        "verás cartas (FLA-27)":             "Al principio verás cartas" in html,
        "empezarás a ver (FLA-28)":          "empezarás a ver" in html,
        "Si sí la sabías (FLA-29)":          "Si sí la sabías" in html,
        "quitártelas (FLA-30)":              "quitártelas de encima" in html,
        # Controles inversos
        "NO 'Repeticion'":                   "Repeticion" not in html,
        "NO 'util para'":                    ">Util para" not in html,
        "NO 'maratonicas'":                  "maratonicas" not in html,
        "NO 'agobiara'":                     "agobiara" not in html,
        "NO 'quitartelas'":                  "quitartelas" not in html,
    }
    fails = 0
    for k, v in checks.items():
        print(("[OK]  " if v else "[FAIL]"), k)
        if not v: fails += 1
    print()
    print("RESULTADO:", "COMPLETA" if fails == 0 else f"{fails} FALLOS")
finally:
    u.delete()