"""
Tarjeta contextual para /biblioteca/ (Biblioteca de Ejercicios).
Explica filtros, sistema de puntos y conecta con ranking/estadisticas.
Auto-detecta template. Idempotente.
"""
import os
import sys
import re
import inspect
import subprocess
from pathlib import Path

sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()

from django.urls import resolve, reverse, NoReverseMatch

print("=" * 78)
print("TARJETA CONTEXTUAL EN /biblioteca/")
print("=" * 78)

# ── 1. Resolve URL ─────────────────────────────────────────────
try:
    match = resolve("/biblioteca/")
except Exception as e:
    print(f"[FAIL] No se resuelve /biblioteca/: {e}")
    sys.exit(1)

print(f"\n[1] URL /biblioteca/")
print(f"    view:      {match.func.__name__}")
print(f"    name:      {match.url_name or '—'}")
print(f"    namespace: {match.namespace or '—'}")

# ── 2. Find template ──────────────────────────────────────────
try:
    src = inspect.getsource(match.func)
    renders = re.findall(r'render\(request,\s*["\']([^"\']+)["\']', src)
except Exception:
    renders = []

if not renders:
    print(f"\n[2] [FAIL] No se detecto template")
    sys.exit(1)

tpl_path = None
for r in renders:
    p = Path("core/templates") / r
    if p.exists():
        tpl_path = p
        break

if not tpl_path:
    print(f"\n[2] [FAIL] Template no existe: {renders}")
    sys.exit(1)

content = tpl_path.read_text(encoding="utf-8")
print(f"\n[2] Template: {tpl_path}")
print(f"    Tamano: {len(content)} bytes")

# ── 3. Idempotencia ──────────────────────────────────────────
ID_TARJETA = "tarjeta-como-usar-biblioteca"
if ID_TARJETA in content or "tarjeta-como-usar-biblioteca" in content:
    print(f"\n[3] [SKIP] La tarjeta ya existe en {tpl_path.name}")
    sys.exit(0)

# ── 4. Verificar URLs ────────────────────────────────────────
print(f"\n[3] Verificando URLs disponibles:")
urls_ok = {}
candidatos = [
    ("estudiante:mi_ranking",        "Ver ranking",         "fa-trophy"),
    ("estudiante:mis_evaluaciones",  "Mis evaluaciones",    "fa-clipboard-check"),
    ("estudiante:mis_estadisticas",  "Mis estadisticas",    "fa-chart-line"),
    ("estudiante:estadisticas",      "Mis estadisticas",    "fa-chart-line"),
    ("lectura:progreso",             "Progreso lectura",    "fa-book-open"),
    ("ver_tecnicas",                 "Explorar tecnicas",   "fa-list-check"),
]

for name, label, icon in candidatos:
    try:
        url = reverse(name)
        print(f"    [OK]   {name:<32} -> {url}")
        if label not in urls_ok:
            urls_ok[label] = (name, icon)
    except NoReverseMatch:
        print(f"    [FAIL] {name:<32}")

# ── 5. Detectar bloque ───────────────────────────────────────
bloque = None
for b in ["panel", "content", "main", "contenido"]:
    if f"{{% block {b} %}}" in content:
        bloque = b
        break

if not bloque:
    print(f"\n[4] [FAIL] No se encontro bloque (panel, content, main, contenido)")
    print(f"    Bloques detectados:")
    for m in re.finditer(r"{%\s*block\s+(\w+)", content):
        print(f"      - {m.group(1)}")
    sys.exit(1)

print(f"\n[4] Bloque: '{bloque}'")

# ── 6. Construir botones ─────────────────────────────────────
botones_preferidos = ["Ver ranking", "Mis evaluaciones", "Mis estadisticas"]
botones = [b for b in botones_preferidos if b in urls_ok]

if len(botones) < 1:
    print(f"\n[5] [FAIL] Ningun boton resuelve")
    sys.exit(1)

botones_html = "\n".join([
    f'''                <a href="{{% url '{urls_ok[b][0]}' %}}" class="btn btn-sm btn-primary">
                    <i class="fas {urls_ok[b][1]}"></i> {b}
                </a>'''
    for b in botones
])

# ── 7. Construir tarjeta ────────────────────────────────────
tarjeta = f"""

    <div class="card border-info mb-4 shadow-sm" id="{ID_TARJETA}">
        <div class="card-body">
            <h5 class="card-title mb-2">
                <i class="fas fa-dumbbell text-info"></i> ¿Cómo aprovechar la biblioteca?
            </h5>
            <p class="card-text text-muted small mb-2">
                Aqui tienes todos los ejercicios disponibles. Cada uno vale <strong>10 puntos</strong>.
                Asi puedes sacarles partido:
            </p>
            <ul class="small mb-3 ps-3">
                <li><strong>Filtra por categoria</strong> (antropolinguistica, gramatica, sintaxis...) para centrarte en un area.</li>
                <li><strong>Filtra por nivel</strong> para elegir la dificultad adecuada.</li>
                <li><strong>Busca por tema</strong> si ya sabes que quieres practicar.</li>
                <li><strong>Revisa tus errores</strong> despues: cada fallo te dice que repasar.</li>
            </ul>
            <div class="d-flex gap-2 flex-wrap">
{botones_html}
            </div>
        </div>
    </div>
"""

# ── 8. Insertar ─────────────────────────────────────────────
marker = f"{{% block {bloque} %}}"
pos = content.find(marker)
if pos == -1:
    print(f"\n[5] [FAIL] No se encontro '{marker}'")
    sys.exit(1)

content = content[:pos+len(marker)] + tarjeta + content[pos+len(marker):]
tpl_path.write_text(content, encoding="utf-8")
print(f"\n[5] [OK] Tarjeta insertada. Nuevo tamano: {len(content)} bytes")

# ── 9. Verificar ────────────────────────────────────────────
print(f"\n[6] Verificando manage.py check:")
r = subprocess.run([sys.executable, "manage.py", "check"], capture_output=True, text=True)
if r.returncode != 0:
    print(f"    [FAIL] {r.stdout}")
    sys.exit(1)
print("    [OK] pasa")

# ── 10. Test client ─────────────────────────────────────────
print(f"\n[7] Test client /biblioteca/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_biblioteca", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()

# Sin login (vista publica)
r = c.get("/biblioteca/")
print(f"    /biblioteca/ (sin login) -> {r.status_code}")
if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    if ID_TARJETA in html:
        print(f"    [OK] Tarjeta aparece sin login")

# Con login
c.login(username="test_biblioteca", password="Test1234!")
r2 = c.get("/biblioteca/")
print(f"    /biblioteca/ (con login) -> {r2.status_code}")
if r2.status_code == 200:
    html = r2.content.decode("utf-8", errors="replace")
    if ID_TARJETA in html:
        print(f"    [OK] Tarjeta aparece con login")
    else:
        print(f"    [WARN] Tarjeta NO aparece (bloque no renderizado)")

u.delete()

print()
print("=" * 78)
print("*** TARJETA INSTALADA EN /biblioteca/ ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/biblioteca/")