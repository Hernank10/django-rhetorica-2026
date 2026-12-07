"""_verify_mi_ranking.py - Verificacion final /estudiante/ranking/"""
import sys, os
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
U = get_user_model()
u, _ = U.objects.get_or_create(username="verify_ranking_final", defaults={"is_active": True})
u.set_password("T1234!"); u.save()

try:
    c = Client(); assert c.login(username="verify_ranking_final", password="T1234!"), "login fallo"
    r = c.get("/estudiante/ranking/")
    html = r.content.decode("utf-8", errors="replace")
    print("status:", r.status_code); print()
    if r.status_code != 200:
        print(f"[FAIL] Status {r.status_code}"); sys.exit(1)

    checks = {
        "Qué 4 dimensiones (RANK-01)":         "Qué 4 dimensiones" in html,
        "de más peso (RANK-02)":               "de más peso" in html,
        "A más respuestas (RANK-03a)":         "A más respuestas correctas" in html,
        "correctas, más arriba (RANK-03b)":    "correctas, más arriba" in html,
        "verás cómo tu posición (RANK-04)":    "verás cómo tu posición" in html,
        "Tu posición depende (RANK-05)":       "Tu posición depende" in html,
        "determinan tu posición (RANK-06)":    "determinan tu posición" in html,
        "Precisión en ejercicios (RANK-07)":   "Precisión en ejercicios" in html,
        "fallas la mayoría (RANK-08)":         "fallas la mayoría" in html,
        "la mayoría de compañeros (RANK-09)":  "la mayoría de compañeros" in html,
        "Comprensión Lectora (RANK-10)":       "Comprensión Lectora" in html,
        "del primer módulo (RANK-11)":         "del primer módulo" in html,
        "4ª dimensión (RANK-12)":              "4ª dimensión" in html,
        "los sábados (RANK-13)":               "los sábados" in html,
        "Si estás en 0 (RANK-14)":             "Si estás en 0" in html,
        "Estás en el último (RANK-15)":        "Estás en el" in html and "Estas en el" not in html,
        "aún no has respondido (RANK-16)":     "aún no has respondido" in html,
        "también está empezando (RANK-17)":    "también está empezando" in html,
        "Su valor está (RANK-18)":             "Su valor está en" in html,
        "te mantendrían (RANK-19)":            "te mantendrían en el fondo" in html,
        "Compárate con el promedio (RANK-20)": "Compárate con el promedio" in html,
        "Inscríbete en 1 curso (RANK-21)":     "Inscríbete en 1 curso" in html,
        # Controles inversos
        "NO '4a dimension'":                   "4a dimension" not in html,
        "NO 'Comprension'":                    "Comprension" not in html,
        "NO 'Precision'":                      "Precision en ejercicios" not in html,
        "NO 'mayoria'":                        "mayoria" not in html,
        "NO 'companeros'":                     "companeros" not in html,
        "NO 'sabados' (sin tilde)":            "los sabados" not in html,
        "NO 'mantendrian'":                    "mantendrian" not in html,
        "NO 'Inscribete'":                     "Inscribete" not in html,
    }
    fails = 0
    for k, v in checks.items():
        print(("[OK]  " if v else "[FAIL]"), k)
        if not v: fails += 1
    print()
    print("RESULTADO:", "COMPLETA" if fails == 0 else f"{fails} FALLOS")
finally:
    u.delete()