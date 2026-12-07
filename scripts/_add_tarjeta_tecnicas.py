"""
Tarjeta academica para /tecnicas/ (Tecnicas Retoricas).
Explica que son las tecnicas, como se relacionan con gramatica/sintaxis/lectura
y como practicarlas. Auto-detecta template. Idempotente.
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
print("TARJETA ACADEMICA EN /tecnicas/")
print("=" * 78)

# ── 1. Resolve URL ─────────────────────────────────────────────
try:
    match = resolve("/tecnicas/")
except Exception as e:
    print(f"[FAIL] No se resuelve /tecnicas/: {e}")
    sys.exit(1)

print(f"\n[1] URL /tecnicas/")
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
ID_TARJETA = "tarjeta-tecnicas-retoricas"
if ID_TARJETA in content:
    print(f"\n[3] [SKIP] La tarjeta ya existe en {tpl_path.name}")
    sys.exit(0)

# ── 4. Verificar URLs ────────────────────────────────────────
print(f"\n[3] Verificando URLs disponibles:")
urls_ok = {}
candidatos = [
    ("lectura:flashcards_lectura",   "Flashcards lectura",   "fa-layer-group"),
    ("lectura:flashcards_sesion",    "Sesion flashcards",    "fa-play-circle"),
    ("biblioteca",                   "Biblioteca ejercicios","fa-dumbbell"),
    ("redaccion_tecnicas",           "Tecnicas redaccion",   "fa-pen-fancy"),
    ("gramatica:indice",             "Gramatica",            "fa-spell-check"),
    ("sintaxis:indice",              "Sintaxis",             "fa-sitemap"),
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
botones_preferidos = ["Flashcards lectura", "Biblioteca ejercicios", "Tecnicas redaccion"]
botones = [b for b in botones_preferidos if b in urls_ok]

if not botones:
    print(f"\n[5] [FAIL] Ningun boton resuelve")
    sys.exit(1)

botones_html = "\n".join([
    f'''                    <a href="{{% url '{urls_ok[b][0]}' %}}" class="btn btn-sm btn-outline-dark">
                        {b} <i class="fas {urls_ok[b][1]} ms-1"></i>
                    </a>'''
    for b in botones
])

# ── 7. Construir tarjeta academica ─────────────────────────
tarjeta = f"""

    <div class="card mb-4 shadow-sm" id="{ID_TARJETA}"
         style="border: 1px solid #dee2e6; border-left: 4px solid #212529;">
        <div class="card-body" style="font-family: Georgia, 'Times New Roman', serif;">
            <div class="d-flex justify-content-between align-items-start mb-3">
                <div>
                    <p class="text-uppercase mb-1" style="font-size: 0.7rem; letter-spacing: 0.1em; color: #6c757d;">
                        Catalogo de tecnicas
                    </p>
                    <h5 class="mb-0" style="font-weight: 400; color: #212529;">
                        Tecnicas retoricas y linguisticas
                    </h5>
                </div>
                <span class="badge bg-dark rounded-0" style="font-size: 0.7rem; letter-spacing: 0.05em;">
                    10 tecnicas
                </span>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.9rem; line-height: 1.6;">
                Cada tecnica trabaja un aspecto del lenguaje, organizadas por area:
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.85rem;">
                <div class="col-6 col-md-4">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.7rem; color: #6c757d;">Morfologia</div>
                        <div style="color: #212529;">Estructura de palabras</div>
                    </div>
                </div>
                <div class="col-6 col-md-4">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.7rem; color: #6c757d;">Sintaxis</div>
                        <div style="color: #212529;">Orden de la oracion</div>
                    </div>
                </div>
                <div class="col-6 col-md-4">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.7rem; color: #6c757d;">Lexico</div>
                        <div style="color: #212529;">Vocabulario y sentido</div>
                    </div>
                </div>
                <div class="col-6 col-md-4">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.7rem; color: #6c757d;">Redaccion</div>
                        <div style="color: #212529;">Composicion escrita</div>
                    </div>
                </div>
                <div class="col-6 col-md-4">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.7rem; color: #6c757d;">Filologia</div>
                        <div style="color: #212529;">Origen y evolucion</div>
                    </div>
                </div>
            </div>

            <hr style="margin: 1rem 0;">

            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <i class="fas fa-info-circle me-1"></i>
                <em>Cada tecnica incluye ejemplos correctos e incorrectos, reglas de uso
                y ejercicios practicos. Puedes repasarlas con flashcards o ponerlas a prueba
                en la biblioteca de ejercicios.</em>
            </p>

            <div class="d-flex gap-2 flex-wrap mt-3">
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
print(f"\n[5] [OK] Tarjeta academica insertada. Nuevo tamano: {len(content)} bytes")

# ── 9. Verificar ────────────────────────────────────────────
print(f"\n[6] Verificando manage.py check:")
r = subprocess.run([sys.executable, "manage.py", "check"], capture_output=True, text=True)
if r.returncode != 0:
    print(f"    [FAIL] {r.stdout}")
    sys.exit(1)
print("    [OK] pasa")

# ── 10. Test client ─────────────────────────────────────────
print(f"\n[7] Test client /tecnicas/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_tecnicas", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
r = c.get("/tecnicas/")
print(f"    /tecnicas/ -> {r.status_code}")
if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    if ID_TARJETA in html:
        print(f"    [OK] Tarjeta academica aparece en /tecnicas/")
    else:
        print(f"    [WARN] Tarjeta NO aparece (bloque no renderizado)")

u.delete()

print()
print("=" * 78)
print("*** TARJETA ACADEMICA INSTALADA ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/tecnicas/")