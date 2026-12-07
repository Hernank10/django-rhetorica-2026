"""
Tarjeta contextual para /certificaciones/ (vista publica/oficial).
Explica que certificaciones existen y como obtenerlas.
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
print("TARJETA CONTEXTUAL EN /certificaciones/")
print("=" * 78)

# ── 1. Resolve URL ─────────────────────────────────────────────
try:
    match = resolve("/certificaciones/")
except Exception as e:
    print(f"[FAIL] No se resuelve /certificaciones/: {e}")
    sys.exit(1)

print(f"\n[1] URL /certificaciones/")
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
ID_TARJETA = "tarjeta-guia-certificaciones"
if ID_TARJETA in content or "tarjeta-guia-certificaciones" in content:
    print(f"\n[3] [SKIP] La tarjeta ya existe en {tpl_path.name}")
    sys.exit(0)

# ── 4. Verificar URLs ────────────────────────────────────────
print(f"\n[3] Verificando URLs disponibles:")
urls_ok = {}
candidatos = [
    ("lectura:guia_certificados",    "Leer guia",          "fa-book"),
    ("estudiante:mis_certificados",  "Mis certificados",   "fa-certificate"),
    ("estudiante:certificados",      "Mis certificados",   "fa-certificate"),
    ("verificar_certificado_publico","Verificar codigo",   "fa-check-circle"),
    ("lectura:progreso",             "Mi progreso",        "fa-chart-line"),
]

for name, label, icon in candidatos:
    try:
        # Para verificar_certificado_publico necesitamos un codigo de prueba
        if name == "verificar_certificado_publico":
            url = reverse(name, args=["TEST"])
        else:
            url = reverse(name)
        print(f"    [OK]   {name:<35} -> {url}")
        if label not in urls_ok:
            urls_ok[label] = (name, icon, url)
    except NoReverseMatch:
        print(f"    [FAIL] {name:<35}")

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

# ── 6. Construir tarjeta ────────────────────────────────────
# Vista publica: explicar que es una certificacion, como obtenerla, como verificarla
botones = []
if "Mis certificados" in urls_ok:
    name, icon, _ = urls_ok["Mis certificados"]
    botones.append(f'''                <a href="{{% url '{name}' %}}" class="btn btn-sm btn-primary">
                    <i class="fas {icon}"></i> Mis certificados
                </a>''')

if "Leer guia" in urls_ok:
    name, icon, _ = urls_ok["Leer guia"]
    botones.append(f'''                <a href="{{% url '{name}' %}}" class="btn btn-sm btn-outline-primary">
                    <i class="fas {icon}"></i> Leer guia completa
                </a>''')

if "Verificar codigo" in urls_ok:
    # Usa un placeholder de codigo en el href — el usuario lo cambia
    botones.append(f'''                <a href="/verificar/CODIGO/" class="btn btn-sm btn-outline-secondary">
                    <i class="fas fa-check-circle"></i> Verificar un codigo
                </a>''')

if len(botones) < 1:
    print(f"\n[5] [FAIL] Ningun boton resuelve")
    sys.exit(1)

botones_html = "\n".join(botones)

tarjeta = f"""

    <div class="card border-success mb-4 shadow-sm" id="{ID_TARJETA}">
        <div class="card-body">
            <h5 class="card-title mb-2">
                <i class="fas fa-certificate text-success"></i> ¿Cómo funcionan las certificaciones?
            </h5>
            <p class="card-text text-muted small mb-2">
                Las certificaciones reconocen tu progreso al completar módulos de aprendizaje.
                Cada certificado incluye un <strong>código unico</strong> que cualquiera puede verificar.
            </p>
            <ol class="small mb-3 ps-3">
                <li><strong>Completa el modulo:</strong> lee los textos y aprueba los ejercicios.</li>
                <li><strong>Obten el certificado:</strong> aparece automaticamente en tu panel.</li>
                <li><strong>Descarga el PDF:</strong> con tu nombre, fecha y codigo de verificacion.</li>
                <li><strong>Compartelo:</strong> cualquiera puede verificar su autenticidad en la URL del codigo.</li>
            </ol>
            <div class="d-flex gap-2 flex-wrap">
{botones_html}
            </div>
        </div>
    </div>
"""

# ── 7. Insertar ─────────────────────────────────────────────
marker = f"{{% block {bloque} %}}"
pos = content.find(marker)
if pos == -1:
    print(f"\n[5] [FAIL] No se encontro '{marker}'")
    sys.exit(1)

content = content[:pos+len(marker)] + tarjeta + content[pos+len(marker):]
tpl_path.write_text(content, encoding="utf-8")
print(f"\n[5] [OK] Tarjeta insertada. Nuevo tamano: {len(content)} bytes")

# ── 8. Verificar ────────────────────────────────────────────
print(f"\n[6] Verificando manage.py check:")
r = subprocess.run([sys.executable, "manage.py", "check"], capture_output=True, text=True)
if r.returncode != 0:
    print(f"    [FAIL] {r.stdout}")
    sys.exit(1)
print("    [OK] pasa")

# ── 9. Test client ─────────────────────────────────────────
print(f"\n[7] Test client /certificaciones/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_cert_tarjeta", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
# Primero SIN login (vista publica)
r = c.get("/certificaciones/")
print(f"    /certificaciones/ (sin login) -> {r.status_code}")

if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    if ID_TARJETA in html:
        print(f"    [OK] Tarjeta aparece sin login")
    else:
        print(f"    [WARN] Tarjeta NO aparece sin login")

# Ahora CON login
c.login(username="test_cert_tarjeta", password="Test1234!")
r2 = c.get("/certificaciones/")
print(f"    /certificaciones/ (con login) -> {r2.status_code}")

if r2.status_code == 200:
    html = r2.content.decode("utf-8", errors="replace")
    if ID_TARJETA in html:
        print(f"    [OK] Tarjeta aparece con login")

u.delete()

print()
print("=" * 78)
print("*** TARJETA INSTALADA EN /certificaciones/ ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/certificaciones/")