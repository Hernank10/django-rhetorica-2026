"""
Tarjeta contextual para /dashboard/gamificacion/.
Motivadora: explica como ganar puntos, muestra tabla de acciones y conecta
con las secciones que dan puntos (ejercicios, cursos, evaluaciones, logros).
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
print("TARJETA GAMIFICACION EN /dashboard/gamificacion/")
print("=" * 78)

# ── 1. Resolve URL ─────────────────────────────────────────────
try:
    match = resolve("/dashboard/gamificacion/")
except Exception as e:
    print(f"[FAIL] No se resuelve /dashboard/gamificacion/: {e}")
    sys.exit(1)

print(f"\n[1] URL /dashboard/gamificacion/")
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
ID_TARJETA = "tarjeta-como-ganar-puntos"
if ID_TARJETA in content:
    print(f"\n[3] [SKIP] La tarjeta ya existe en {tpl_path.name}")
    sys.exit(0)

# ── 4. Verificar URLs ────────────────────────────────────────
print(f"\n[3] Verificando URLs disponibles:")
urls_ok = {}
candidatos = [
    ("biblioteca",                   "Biblioteca ejercicios","fa-dumbbell"),
    ("estudiante:cursos",            "Explorar cursos",      "fa-graduation-cap"),
    ("estudiante:mis_evaluaciones",  "Mis evaluaciones",     "fa-clipboard-check"),
    ("estudiante:mi_ranking",        "Ver ranking",          "fa-trophy"),
    ("estudiante:mis_logros",        "Mis logros",           "fa-medal"),
    ("estudiante:mis_certificados",  "Mis certificados",     "fa-certificate"),
    ("lectura:flashcards_sesion",    "Repasar flashcards",   "fa-layer-group"),
]

for name, label, icon in candidatos:
    try:
        url = reverse(name)
        print(f"    [OK]   {name:<32} -> {url}")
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

# ── 6. Construir botones ────────────────────────────────────
botones_preferidos = ["Biblioteca ejercicios", "Explorar cursos", "Ver ranking"]
botones = [b for b in botones_preferidos if b in urls_ok]

if not botones:
    print(f"\n[5] [FAIL] Ningun boton resuelve")
    sys.exit(1)

botones_html = "\n".join([
    f'''                    <a href="{{% url '{urls_ok[b][0]}' %}}" class="btn btn-sm btn-dark">
                        <i class="fas {urls_ok[b][1]}"></i> {b}
                    </a>'''
    for b in botones
])

# ── 7. Construir tarjeta motivadora ────────────────────────
# Estilo: dorado/amarillo (warning), botones oscuros (contraste), tabla de puntos
tarjeta = f"""

    <div class="card mb-4 shadow-sm" id="{ID_TARJETA}"
         style="border: 1px solid #dee2e6; border-top: 4px solid #ffc107;">
        <div class="card-body">
            <div class="d-flex justify-content-between align-items-start mb-3">
                <div>
                    <p class="text-uppercase mb-1" style="font-size: 0.7rem; letter-spacing: 0.1em; color: #6c757d;">
                        Progresion
                    </p>
                    <h5 class="mb-0" style="color: #212529;">
                        <i class="fas fa-bolt text-warning"></i> Como ganar puntos y subir de nivel
                    </h5>
                </div>
                <span class="badge bg-warning text-dark rounded-0" style="font-size: 0.7rem;">
                    Nivel 1
                </span>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.9rem;">
                Cada accion en la plataforma suma puntos. Estas son las recompensas principales:
            </p>

            <table class="table table-sm mb-3" style="font-size: 0.85rem;">
                <thead style="border-bottom: 2px solid #dee2e6;">
                    <tr>
                        <th style="font-weight: 500; color: #6c757d;">Accion</th>
                        <th class="text-end" style="font-weight: 500; color: #6c757d;">Puntos</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td>Completar un ejercicio</td>
                        <td class="text-end"><span class="badge bg-dark rounded-0">+10</span></td>
                    </tr>
                    <tr>
                        <td>Repasar una sesion de flashcards</td>
                        <td class="text-end"><span class="badge bg-dark rounded-0">+5</span></td>
                    </tr>
                    <tr>
                        <td>Aprobar una evaluacion</td>
                        <td class="text-end"><span class="badge bg-dark rounded-0">+50</span></td>
                    </tr>
                    <tr>
                        <td>Completar un curso</td>
                        <td class="text-end"><span class="badge bg-dark rounded-0">+500</span></td>
                    </tr>
                    <tr>
                        <td>Obtener una certificacion</td>
                        <td class="text-end"><span class="badge bg-dark rounded-0">+200</span></td>
                    </tr>
                </tbody>
            </table>

            <p class="text-secondary mb-3" style="font-size: 0.85rem;">
                <i class="fas fa-info-circle me-1"></i>
                <em>Con 100 puntos subes al Nivel 2. Desbloqueas logros cada 5 acciones completadas.
                Con 26 logros disponibles, hay mucho por descubrir.</em>
            </p>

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
print(f"\n[7] Test client /dashboard/gamificacion/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_gamif", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_gamif", password="Test1234!")
r = c.get("/dashboard/gamificacion/")
print(f"    /dashboard/gamificacion/ -> {r.status_code}")
if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    if ID_TARJETA in html:
        print(f"    [OK] Tarjeta aparece")
        for b in botones:
            if b in html:
                print(f"    [OK] Boton '{b}'")
    else:
        print(f"    [WARN] Tarjeta NO aparece (bloque no renderizado)")

u.delete()

print()
print("=" * 78)
print("*** TARJETA GAMIFICACION INSTALADA ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/dashboard/gamificacion/")