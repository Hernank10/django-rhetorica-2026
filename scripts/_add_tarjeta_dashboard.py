"""
Tarjeta contextual para /dashboard/.
Auto-detecta si es gamificacion o dashboard generico y aplica la tarjeta adecuada.
Verifica URLs antes de insertar. Idempotente.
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
print("TARJETA CONTEXTUAL EN /dashboard/")
print("=" * 78)

# ── 1. Resolve URL ─────────────────────────────────────────────
try:
    match = resolve("/dashboard/")
except Exception as e:
    print(f"[FAIL] No se resuelve /dashboard/: {e}")
    sys.exit(1)

print(f"\n[1] URL /dashboard/")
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

# ── 3. Detectar tipo ─────────────────────────────────────────
senales_gamif = ["gamif", "xp", "logro", "racha", "streak", "nivel", "punto"]
is_gamification = any(k in content.lower() for k in senales_gamif)

print(f"\n[3] Tipo de dashboard:")
print(f"    Es gamificacion: {is_gamification}")
if is_gamification:
    print(f"    (senales detectadas: {[k for k in senales_gamif if k in content.lower()]})")

# ── 4. Idempotencia ──────────────────────────────────────────
ID_GAMIF = "tarjeta-como-ganar-xp"
ID_GEN = "tarjeta-dashboard-acciones"

if ID_GAMIF in content or ID_GEN in content:
    print(f"\n[4] [SKIP] Tarjeta ya existe")
    sys.exit(0)

# ── 5. Verificar URLs ────────────────────────────────────────
print(f"\n[4] Verificando URLs disponibles:")
urls_ok = {}
candidatos = [
    ("lectura:flashcards_sesion",  "Practicar flashcards", "fa-layer-group"),
    ("lectura:flashcards_lectura", "Catalogo flashcards",  "fa-layer-group"),
    ("estudiante:cursos",          "Explorar cursos",      "fa-graduation-cap"),
    ("estudiante:logros",          "Ver logros",           "fa-trophy"),
    ("estudiante:mis_logros",      "Ver logros",           "fa-trophy"),
    ("estudiante:certificados",    "Certificados",         "fa-certificate"),
    ("estudiante:mis_certificados","Certificados",         "fa-certificate"),
    ("estudiante:estadisticas",    "Estadisticas",         "fa-chart-line"),
    ("estudiante:mis_estadisticas","Estadisticas",         "fa-chart-line"),
]

for name, label, icon in candidatos:
    try:
        url = reverse(name)
        print(f"    [OK]   {name:<32} -> {url}")
        if label not in urls_ok:
            urls_ok[label] = (name, icon)
    except NoReverseMatch:
        print(f"    [FAIL] {name:<32}")

# ── 6. Construir tarjeta segun tipo ─────────────────────────
if is_gamification:
    ID = ID_GAMIF
    border = "warning"
    icon = "fa-trophy text-warning"
    titulo = "¿Cómo ganar más XP?"
    intro = "Tu progreso se mide en puntos de experiencia. Estas son las acciones que más XP te dan:"
    items = [
        "<strong>Leer un texto completo</strong> → +50 XP",
        "<strong>Repasar 10 flashcards</strong> → +30 XP",
        "<strong>Aprobar una evaluación</strong> → +100 XP",
        "<strong>Completar un curso</strong> → +500 XP",
    ]
    botones_preferidos = ["Practicar flashcards", "Explorar cursos", "Ver logros"]
else:
    ID = ID_GEN
    border = "primary"
    icon = "fa-arrow-right text-primary"
    titulo = "Tu siguiente paso"
    intro = "Desde este panel puedes seguir avanzando:"
    items = [
        "<strong>Repasa</strong> con flashcards (5 min al día)",
        "<strong>Explora</strong> los cursos disponibles",
        "<strong>Consulta</strong> tus certificados",
    ]
    botones_preferidos = ["Practicar flashcards", "Explorar cursos", "Certificados"]

# Filtrar botones que resuelven
botones = [b for b in botones_preferidos if b in urls_ok]

if len(botones) < 2:
    print(f"\n[4] [FAIL] Muy pocos botones resuelven: {botones}")
    sys.exit(1)

print(f"\n[5] Tarjeta a instalar: {titulo}")
print(f"    ID: {ID}")
print(f"    Botones: {botones}")

# ── 7. Construir HTML ────────────────────────────────────────
items_html = "\n".join([f"                <li>{it}</li>" for it in items])
buttons_html = "\n".join([
    f'''                <a href="{{% url '{urls_ok[b][0]}' %}}" class="btn btn-sm btn-primary">
                    <i class="fas {urls_ok[b][1]}"></i> {b}
                </a>'''
    for b in botones
])

tarjeta = f"""

    <div class="card border-{border} mb-4 shadow-sm" id="{ID}">
        <div class="card-body">
            <h5 class="card-title mb-2">
                <i class="fas {icon}"></i> {titulo}
            </h5>
            <p class="card-text text-muted small mb-2">
                {intro}
            </p>
            <ul class="small mb-3 ps-3">
{items_html}
            </ul>
            <div class="d-flex gap-2 flex-wrap">
{buttons_html}
            </div>
        </div>
    </div>
"""

# ── 8. Detectar bloque ───────────────────────────────────────
bloque = None
for b in ["panel", "content", "main", "contenido"]:
    if f"{{% block {b} %}}" in content:
        bloque = b
        break

if not bloque:
    print(f"\n[6] [FAIL] No se encontro bloque (panel, content, main, contenido)")
    print(f"    Bloques detectados:")
    for m in re.finditer(r"{%\s*block\s+(\w+)", content):
        print(f"      - {m.group(1)}")
    sys.exit(1)

print(f"\n[6] Bloque: '{bloque}'")

# ── 9. Insertar ─────────────────────────────────────────────
marker = f"{{% block {bloque} %}}"
pos = content.find(marker)
content = content[:pos+len(marker)] + tarjeta + content[pos+len(marker):]
tpl_path.write_text(content, encoding="utf-8")
print(f"\n[7] [OK] Tarjeta insertada. Nuevo tamano: {len(content)} bytes")

# ── 10. Verificar ────────────────────────────────────────────
print(f"\n[8] Verificando manage.py check:")
r = subprocess.run([sys.executable, "manage.py", "check"], capture_output=True, text=True)
if r.returncode != 0:
    print(f"    [FAIL] {r.stdout}")
    sys.exit(1)
print("    [OK] pasa")

# ── 11. Test client ─────────────────────────────────────────
print(f"\n[9] Test client /dashboard/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_dash_tarjeta", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_dash_tarjeta", password="Test1234!")
r = c.get("/dashboard/")
print(f"    /dashboard/ -> {r.status_code}")

if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    if ID in html:
        print(f"    [OK] Tarjeta '{ID}' aparece en HTML")
        for b in botones:
            if b in html:
                print(f"    [OK] Boton '{b}'")
    else:
        print(f"    [WARN] Tarjeta '{ID}' NO aparece (bloque no renderizado)")

u.delete()

print()
print("=" * 78)
print("*** TARJETA INSTALADA ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/dashboard/")