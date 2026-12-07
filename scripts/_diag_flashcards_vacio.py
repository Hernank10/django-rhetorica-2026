"""_diag_flashcards_vacio.py - Por que /lectura/flashcards/ esta vacio"""
import sys, os, re, subprocess
from pathlib import Path

cwd = Path.cwd()
print("=" * 78)
print("DIAGNOSTICO: /lectura/flashcards/ vacio")
print("=" * 78)

# [1] Vista en views_lectura.py
print("\n[1] Imports en views_lectura.py")
views = (cwd / "core" / "views_lectura.py").read_text(encoding="utf-8")
for line in views.split('\n')[:20]:
    if line.strip().startswith(('from', 'import')):
        print(f"  {line}")

print("\n[1b] Funciones con 'flash'/'srs'/'tecnica'")
for m in re.finditer(r'def\s+(\w*(?:flash|srs|tecnica|card)\w*)\s*\(', views, re.IGNORECASE):
    line_no = views[:m.start()].count('\n') + 1
    print(f"  L{line_no}: def {m.group(1)}(...)")
    end = views.find('\ndef ', m.end())
    if end == -1: end = min(m.end() + 2500, len(views))
    body = views[m.start():end]
    for line in body.split('\n')[:40]:
        s = line.strip()
        if any(x in s for x in ['objects', '.filter', 'context', 'render', 'request.', '.user',
                                 'cache', 'tecnica', 'Tecnica', 'SRS', 'srs', 'card', 'Card']):
            print(f"      {s}")

# [2] Tablas DB con conteos
print("\n[2] Tablas DB relacionadas")
try:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
    sys.path.insert(0, ".")
    import django; django.setup()
    from django.db import connection
    with connection.cursor() as cur:
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        for (t,) in cur.fetchall():
            if any(x in t.lower() for x in ['tecnica', 'flash', 'srs', 'card', 'repaso', 'mcer', 'ejercicio', 'leccion']):
                try:
                    cur.execute(f"SELECT COUNT(*) FROM {t}")
                    n = cur.fetchone()[0]
                    marker = " ⚠️ VACIA" if n == 0 else ""
                    print(f"  {t:40s} → {n} filas{marker}")
                except Exception as e:
                    print(f"  {t:40s} → ERROR: {e}")
except Exception as e:
    print(f"  [SKIP] {e}")

# [3] Modelos Django
print("\n[3] Modelos Django con conteo")
try:
    from django.apps import apps
    for model in apps.get_app_config('core').get_models():
        name = model.__name__
        if any(x in name.lower() for x in ['tecnica', 'flash', 'srs', 'card', 'repaso', 'mcer']):
            try:
                n = model.objects.count()
                marker = " ⚠️ VACIA" if n == 0 else ""
                print(f"  {name:30s} → {n} registros{marker}")
            except Exception as e:
                print(f"  {name:30s} → ERROR: {e}")
except Exception as e:
    print(f"  [SKIP] {e}")

# [4] Render
print("\n[4] Render de /lectura/flashcards/")
try:
    from django.test import Client
    from django.contrib.auth import get_user_model
    U = get_user_model()
    u, _ = U.objects.get_or_create(username="diag_flash_vacio", defaults={"is_active": True})
    u.set_password("T1234!"); u.save()
    try:
        c = Client(); c.login(username="diag_flash_vacio", password="T1234!")
        r = c.get("/lectura/flashcards/")
        print(f"  status: {r.status_code}")
        if r.status_code == 200:
            html = r.content.decode("utf-8", errors="replace")
            print(f"  Tamaño HTML: {len(html)} bytes")
            for pat in ['de 100', 'completadas', 'pendientes', 'Practica esta', 'Práctica esta', 'Iniciar sesión']:
                if pat in html:
                    idx = html.find(pat)
                    print(f"  [OK]   '{pat}' → ...{html[max(0,idx-60):idx+60]!r}...")
                else:
                    print(f"  [MISS] '{pat}' no aparece")
            for pat in ['No hay', 'no hay', 'vacio', 'vacío', 'Sin técnicas', '0 de', 'No tienes', 'no tienes']:
                if pat in html:
                    idx = html.find(pat)
                    print(f"  [WARN] '{pat}' → ...{html[max(0,idx-60):idx+60]!r}...")
            if len(html) < 8000:
                print(f"  [WARN] HTML muy corto — la página parece vacía")
    finally:
        u.delete()
except Exception as e:
    print(f"  [SKIP] {e}")

# [5] Template
print("\n[5] Template flashcards_lectura.html")
tpl = cwd / "core" / "templates" / "core" / "lectura" / "flashcards_lectura.html"
if tpl.exists():
    raw = tpl.read_bytes()
    txt = raw.decode("utf-8")
    n_for = len(re.findall(r'{%\s*for\s+', txt))
    n_endfor = len(re.findall(r'{%\s*endfor\s*%}', txt))
    n_if = len(re.findall(r'{%\s*if\s+', txt))
    n_endif = len(re.findall(r'{%\s*endif\s*%}', txt))
    print(f"  Size: {len(raw)} bytes")
    print(f"  {{% for %}}: {n_for} / {{% endfor %}}: {n_endfor}  {'✓ OK' if n_for==n_endfor else '⚠️ DESBALANCEADO'}")
    print(f"  {{% if %}}: {n_if} / {{% endif %}}: {n_endif}  {'✓ OK' if n_if==n_endif else '⚠️ DESBALANCEADO'}")
    for m in re.finditer(r'{%\s*for\s+(\w+)\s+in\s+([^%]+)%}', txt):
        line_no = txt[:m.start()].count('\n') + 1
        print(f"    L{line_no}: {{% for {m.group(1)} in {m.group(2).strip()} %}}")

# [6] Git log
print("\n[6] Últimos 15 commits")
r = subprocess.run(['git','log','--oneline','-15'], capture_output=True, text=True, cwd=str(cwd))
for line in r.stdout.strip().split('\n'):
    print(f"  {line}")

# [7] Migraciones recientes
print("\n[7] Migraciones 0031-0033: RunPython?")
mig_dir = cwd / "core" / "migrations"
for name in ['0031_alter_tecnicagramatical_nivel.py','0032_alter_curso_nivel.py','0033_alter_certificacion_nivel.py']:
    p = mig_dir / name
    if p.exists():
        content = p.read_text(encoding="utf-8")
        ops = 'RunPython' in content or 'RunSQL' in content
        print(f"  {name}: {'⚠️ RunPython/RunSQL' if ops else '✓ solo AlterField'}")

# [8] Commands con delete
print("\n[8] Management commands con .delete()/flush")
cmds_dir = cwd / "core" / "management" / "commands"
if cmds_dir.exists():
    for f in sorted(cmds_dir.glob("*.py")):
        content = f.read_text(encoding="utf-8", errors="replace")
        if '.delete()' in content or 'flush' in content:
            print(f"  ⚠️ {f.name}")