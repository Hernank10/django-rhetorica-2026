"""_diag_mis_evaluaciones.py - Diagnostico ortografia/redaccion en /estudiante/evaluaciones/"""
import sys, re
from pathlib import Path

cwd = Path.cwd()
TPL = cwd / "core" / "templates" / "core" / "estudiante" / "mis_evaluaciones.html"
BASE = cwd / "core" / "templates" / "core" / "estudiante" / "base.html"

RESIDUALES = [
    ("EVAL-01", "cierran cada modulo",             "cierran cada módulo"),
    ("EVAL-02", "que estas inscrito",              "que estás inscrito"),
    ("EVAL-03", "aun no has hecho",                "aún no has hecho"),
    ("EVAL-04", "Como aprovechar",                 "Cómo aprovechar"),
    ("EVAL-05", "el modulo primero",               "el módulo primero"),
    ("EVAL-06", "práctica con los ejercicios",     "practica con los ejercicios"),
    ("EVAL-07", "dice que concepto",               "dice qué concepto"),
    ("EVAL-08", "no estas inscrito",               "no estás inscrito"),
    ("EVAL-09", "ningun curso",                    "ningún curso"),
    ("SUB-01",  "Como obtener, verificar",         "Cómo obtener, verificar"),
]

print("=" * 78)
print("DIAGNOSTICO: /estudiante/evaluaciones/")
print("=" * 78)

for p, label in [(TPL, "TPL"), (BASE, "BASE")]:
    if not p.exists():
        print(f"[FAIL] No existe {label}: {p}"); sys.exit(1)
    raw = p.read_bytes()
    print(f"\n[INFO] [{label}] {p.relative_to(cwd)}  ({len(raw)} bytes, {'CRLF' if b'\\r\\n' in raw else 'LF'})")

tpl_txt  = TPL.read_text(encoding="utf-8")
base_txt = BASE.read_text(encoding="utf-8")

print(f"\n[1] Residuales por archivo\n")
print(f"  {'ID':<8} {'DONDE':<8} {'V':>3}  DESCRIPCION")
print(f"  {'-'*8} {'-'*8} {'-'*3}  {'-'*40}")

pendientes = []
for rid, viejo, nuevo in RESIDUALES:
    n_tpl  = tpl_txt.count(viejo)
    n_base = base_txt.count(viejo)
    if n_tpl:
        print(f"  {rid:<8} {'TPL':<8} {n_tpl:>3}  '{viejo[:45]}'")
        pendientes.append((rid, viejo, nuevo, "TPL"))
    elif n_base:
        print(f"  {rid:<8} {'BASE':<8} {n_base:>3}  '{viejo[:45]}'")
        pendientes.append((rid, viejo, nuevo, "BASE"))
    else:
        print(f"  {rid:<8} {'?':<8} {0:>3}  '{viejo[:45]}'  <- revisar")

print(f"\n  Total pendientes: {len(pendientes)}")

# Extra: buscar "Como obtener" en cualquier template de estudiante
print(f"\n[2] 'Como obtener' en cualquier template del estudiante\n")
for p in (cwd / "core" / "templates" / "core" / "estudiante").glob("*.html"):
    t = p.read_text(encoding="utf-8", errors="replace")
    if "Como obtener" in t:
        print(f"  {p.relative_to(cwd)}")

# Render
print(f"\n[3] Render de /estudiante/evaluaciones/\n")
try:
    import os
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
    sys.path.insert(0, ".")
    import django; django.setup()
    from django.test import Client
    from django.contrib.auth import get_user_model
    U = get_user_model()
    u, _ = U.objects.get_or_create(username="diag_eval", defaults={"is_active": True})
    u.set_password("T1234!"); u.save()
    try:
        c = Client(); c.login(username="diag_eval", password="T1234!")
        r = c.get("/estudiante/evaluaciones/")
        print(f"  status: {r.status_code}")
        if r.status_code == 200:
            html = r.content.decode("utf-8", errors="replace")
            checks = {
                "cierran cada módulo":            "cierran cada módulo" in html,
                "que estás inscrito":             "que estás inscrito" in html,
                "aún no has hecho":               "aún no has hecho" in html,
                "Cómo aprovechar":                "Cómo aprovechar" in html,
                "el módulo primero":              "el módulo primero" in html,
                "practica con los ejercicios":    "practica con los ejercicios" in html,
                "dice qué concepto":              "dice qué concepto" in html,
                "no estás inscrito":              "no estás inscrito" in html,
                "ningún curso":                   "ningún curso" in html,
                "Cómo obtener, verificar":        "Cómo obtener, verificar" in html,
                # Controles inversos: NO deben aparecer
                "modulo (sin tilde) NO":          "modulo" not in html.replace("módulo", ""),
                "estas inscrito NO":              "estas inscrito" not in html,
                "Como obtener NO":                "Como obtener" not in html,
            }
            fails = 0
            for k, v in checks.items():
                print(f"  [{'OK' if v else 'FAIL'}] {k}")
                if not v: fails += 1
            print(f"\n  Fallos render: {fails}")
    finally:
        u.delete()
except Exception as e:
    print(f"  [SKIP] Django: {e}")