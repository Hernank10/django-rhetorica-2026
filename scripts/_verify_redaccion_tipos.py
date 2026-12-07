"""_verify_redaccion_tipos.py (corregido) - verifica badges y options especificamente"""
import sys, os, re
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.test import Client
from django.contrib.auth import get_user_model
U = get_user_model()
u, _ = U.objects.get_or_create(username="verify_tipos", defaults={"is_active": True})
u.set_password("T1234!"); u.save()
try:
    c = Client(); c.login(username="verify_tipos", password="T1234!")
    r = c.get("/redaccion/tecnicas/")
    html = r.content.decode("utf-8", errors="replace")
    print("status:", r.status_code); print()

    # Extraer todos los badges del template
    badges = set(re.findall(r'<span class="badge bg-info text-dark">([^<]*)</span>', html))
    print(f"Badges encontrados: {sorted(badges)}")

    # Extraer todos los <option> de tipos
    opts = set(re.findall(r'<option value="([a-z_]+)"[^>]*>([^<]*)</option>', html))
    print(f"Options tipo: {sorted(opts)}")
    print()

    checks = {
        # Badge espera display con tilde
        "Badge 'Oración simple'":       "Oración simple" in badges,
        "Badge 'Oración coordinada'":   "Oración coordinada" in badges,
        "Badge 'Oración subordinada'":  "Oración subordinada" in badges,
        "Badge 'Oración yuxtapuesta'":  "Oración yuxtapuesta" in badges,
        "Badge 'Párrafo narrativo'":    "Párrafo narrativo" in badges,
        "Badge 'Párrafo descriptivo'":  "Párrafo descriptivo" in badges,
        "Badge 'Párrafo expositivo'":   "Párrafo expositivo" in badges,
        "Badge 'Párrafo argumentativo'":"Párrafo argumentativo" in badges,
        # NO debe aparecer slug crudo en badges
        "NO badge 'oracion_simple'":    "oracion_simple" not in badges,
        "NO badge 'oracion_coordinada'":"oracion_coordinada" not in badges,
        "NO badge 'parrafo_narrativo'": "parrafo_narrativo" not in badges,
        # Options deben mostrar display con tilde
        "Option 'oracion_simple' -> Oración simple":
            any(v == "oracion_simple" and t == "Oración simple" for v, t in opts),
        "Option 'oracion_coordinada' -> Oración coordinada":
            any(v == "oracion_coordinada" and t == "Oración coordinada" for v, t in opts),
        "Option 'parrafo_narrativo' -> Párrafo narrativo":
            any(v == "parrafo_narrativo" and t == "Párrafo narrativo" for v, t in opts),
    }
    fails = 0
    for k, v in checks.items():
        print(("[OK]  " if v else "[FAIL]"), k)
        if not v: fails += 1
    print()
    print("RESULTADO:", "COMPLETA" if fails == 0 else f"{fails} FALLOS")
finally:
    u.delete()