"""_diag_61.py - Que vista y template sirven /dashboard/"""
import sys, os
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

from django.urls import resolve

for url in ["/dashboard/", "/estudiante/"]:
    try:
        m = resolve(url)
        print(f"{url}")
        print(f"  vista:    {m.func.__module__}.{m.func.__name__}")
        print(f"  template: (se resuelve en runtime)")
        print()
    except Exception as e:
        print(f"{url} → ERROR: {e}")

# Buscar todos los render() de dashboard
from pathlib import Path
cwd = Path.cwd()
print("=" * 78)
print("Vistas que renderizan dashboard_estudiante.html o estudiante/dashboard.html")
print("=" * 78)
for py in cwd.glob("core/views*.py"):
    txt = py.read_text(encoding="utf-8", errors="replace")
    for line in txt.split("\n"):
        if "dashboard_estudiante.html" in line or "estudiante/dashboard.html" in line:
            print(f"  {py.name}: {line.strip()}")

# Leer el template alrededor de las líneas 165-185
print()
print("=" * 78)
print("Template core/dashboard_estudiante.html líneas 168-182")
print("=" * 78)
tpl = cwd / "core" / "templates" / "core" / "dashboard_estudiante.html"
if tpl.exists():
    lines = tpl.read_text(encoding="utf-8").split("\n")
    for i in range(167, min(183, len(lines))):
        print(f"  {i+1:>4}: {lines[i]}")
else:
    print(f"  [FAIL] No existe {tpl}")

# Render y buscar "Técnica 01"
print()
print("=" * 78)
print("HTML renderizado de /dashboard/ — contexto de 'Tecnica' o 'tecnica'")
print("=" * 78)
from django.test import Client
from django.contrib.auth import get_user_model
U = get_user_model()
u, _ = U.objects.get_or_create(username="diag_61", defaults={"is_active": True})
u.set_password("T1234!"); u.save()
try:
    c = Client(); c.login(username="diag_61", password="T1234!")
    r = c.get("/dashboard/")
    html = r.content.decode("utf-8", errors="replace")
    import re
    for pat in [r".{0,100}Técnica 01.{0,100}", r".{0,100}Tecnica 01.{0,100}",
                r".{0,60}tecnica\.nombre.{0,60}", r".{0,100}morfologia.{0,100}"]:
        print(f"\n--- {pat} ---")
        n = 0
        for m in re.finditer(pat, html):
            print(f"  {m.group(0)[:200]!r}")
            n += 1
            if n >= 3: break
        if n == 0:
            print("  (sin matches)")
finally:
    u.delete()