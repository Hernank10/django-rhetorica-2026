"""
Tarjeta contextual para /lectura/ (catalogo de textos MCER).
La pagina YA tiene la tarjeta de Guia de certificados. Esta anade
una tarjeta que explica como elegir textos por nivel y tipo.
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
print("TARJETA CATALOGO EN /lectura/")
print("=" * 78)

# ── 1. Resolve URL ─────────────────────────────────────────────
try:
    match = resolve("/lectura/")
except Exception as e:
    print(f"[FAIL] No se resuelve /lectura/: {e}")
    sys.exit(1)

print(f"\n[1] URL /lectura/")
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
ID_TARJETA = "tarjeta-como-elegir-texto"
if ID_TARJETA in content:
    print(f"\n[3] [SKIP] La tarjeta ya existe en {tpl_path.name}")
    sys.exit(0)

# Verificar que la Guia de certificados ya esta (para no duplicar)
tiene_guia = "tarjeta-guia-certificados" in content or "Guia de certificados" in content
print(f"\n[3] Guia de certificados ya presente: {tiene_guia}")

# ── 4. Verificar URLs ────────────────────────────────────────
print(f"\n[4] Verificando URLs disponibles:")
urls_ok = {}
candidatos = [
    ("lectura:flashcards_sesion",    "Repasar flashcards",   "fa-layer-group"),
    ("lectura:flashcards_lectura",   "Catalogo flashcards",  "fa-th"),
    ("lectura:progreso",             "Mi progreso lectura",  "fa-chart-line"),
    ("lectura:guia_certificados",    "Guia certificados",    "fa-certificate"),
    ("estudiante:mis_estadisticas",  "Mis estadisticas",     "fa-chart-bar"),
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
    print(f"\n[5] [FAIL] No se encontro bloque (panel, content, main, contenido)")
    print(f"    Bloques detectados:")
    for m in re.finditer(r"{%\s*block\s+(\w+)", content):
        print(f"      - {m.group(1)}")
    sys.exit(1)

print(f"\n[5] Bloque: '{bloque}'")

# ── 6. Construir botones ────────────────────────────────────
botones_preferidos = ["Repasar flashcards", "Mi progreso lectura", "Mis estadisticas"]
botones = [b for b in botones_preferidos if b in urls_ok]

if not botones:
    print(f"\n[6] [FAIL] Ningun boton resuelve")
    sys.exit(1)

botones_html = "\n".join([
    f'''                    <a href="{{% url '{urls_ok[b][0]}' %}}" class="btn btn-sm btn-outline-dark">
                        <i class="fas {urls_ok[b][1]}"></i> {b}
                    </a>'''
    for b in botones
])

# ── 7. Construir tarjeta ────────────────────────────────────
# Estilo academico: borde lateral oscuro, tipografia serif
tarjeta = f"""

    <div class="card mb-4 shadow-sm" id="{ID_TARJETA}"
         style="border: 1px solid #dee2e6; border-left: 4px solid #212529;">
        <div class="card-body" style="font-family: Georgia, 'Times New Roman', serif;">
            <div class="d-flex justify-content-between align-items-start mb-3">
                <div>
                    <p class="text-uppercase mb-1" style="font-size: 0.7rem; letter-spacing: 0.1em; color: #6c757d;">
                        Guia de lectura
                    </p>
                    <h5 class="mb-0" style="font-weight: 400; color: #212529;">
                        Como elegir un texto
                    </h5>
                </div>
                <span class="badge bg-dark rounded-0" style="font-size: 0.7rem;">
                    36 textos
                </span>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.9rem; line-height: 1.6;">
                Los textos siguen la progresion del <strong>Marco Comun Europeo de Referencia (MCER)</strong>.
                Cada nivel tiene <strong>100 textos disponibles</strong>; empieza por el que corresponda a tu nivel:
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.85rem;">
                <div class="col-6 col-md-4">
                    <div class="p-2 border-start border-2 border-success">
                        <div class="text-uppercase" style="font-size: 0.7rem; color: #6c757d;">A1 - A2</div>
                        <div style="color: #212529;">Textos cortos, vocabulario basico</div>
                    </div>
                </div>
                <div class="col-6 col-md-4">
                    <div class="p-2 border-start border-2 border-warning">
                        <div class="text-uppercase" style="font-size: 0.7rem; color: #6c757d;">B1 - B2</div>
                        <div style="color: #212529;">Textos medios, argumentacion</div>
                    </div>
                </div>
                <div class="col-6 col-md-4">
                    <div class="p-2 border-start border-2 border-danger">
                        <div class="text-uppercase" style="font-size: 0.7rem; color: #6c757d;">C1 - C2</div>
                        <div style="color: #212529;">Textos avanzados, analisis</div>
                    </div>
                </div>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.85rem;">
                <strong>Cada texto incluye:</strong>
            </p>
            <ul class="small mb-3 ps-3" style="font-size: 0.85rem;">
                <li><strong>Nivel MCER</strong> y <strong>tipo</strong> (Literario / Informativo / Argumentativo / Academico).</li>
                <li><strong>Ejercicios de comprension</strong> (entre 3 y 24 por texto).</li>
                <li>Marca de <strong>"Completado"</strong> cuando terminas todos los ejercicios.</li>
                <li>El progreso se suma a tu <strong>recorrido MCER</strong> (visible arriba).</li>
            </ul>

            <hr style="margin: 1rem 0;">

            <p class="text-secondary mb-3" style="font-size: 0.85rem;">
                <i class="fas fa-info-circle me-1"></i>
                <em>Cuando termines un texto, repasa los conceptos clave con
                <strong>flashcards</strong> para fijarlos en memoria a largo plazo.</em>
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
    print(f"\n[6] [FAIL] No se encontro '{marker}'")
    sys.exit(1)

# Insertar DESPUES de la guia de certificados si existe, si no al principio
pos_fin = pos + len(marker)

# Buscar si ya hay una tarjeta de guia para insertar despues
if "tarjeta-guia-certificados" in content:
    # Encontrar el cierre del div de la tarjeta de guia
    marker_guia = 'id="tarjeta-guia-certificados"'
    idx_guia = content.find(marker_guia)
    if idx_guia > 0:
        # Buscar el cierre del div (contando anidamientos)
        depth = 0
        i = idx_guia
        while i < len(content):
            if content[i:i+4] == '<div':
                depth += 1
            elif content[i:i+6] == '</div':
                depth -= 1
                if depth == 0:
                    pos_fin = i + 6
                    break
            i += 1
        print(f"    Insertando despues de tarjeta-guia-certificados (pos {pos_fin})")
    else:
        print(f"    Insertando al principio del bloque")
else:
    print(f"    Insertando al principio del bloque (no hay guia previa)")

content = content[:pos_fin] + tarjeta + content[pos_fin:]

tpl_path.write_text(content, encoding="utf-8")
print(f"\n[7] [OK] Tarjeta insertada. Nuevo tamano: {len(content)} bytes")

# ── 9. Verificar ────────────────────────────────────────────
print(f"\n[8] Verificando manage.py check:")
r = subprocess.run([sys.executable, "manage.py", "check"], capture_output=True, text=True)
if r.returncode != 0:
    print(f"    [FAIL] {r.stdout}")
    sys.exit(1)
print("    [OK] pasa")

# ── 10. Test client ─────────────────────────────────────────
print(f"\n[9] Test client /lectura/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_lectura_cat", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_lectura_cat", password="Test1234!")
r = c.get("/lectura/")
print(f"    /lectura/ -> {r.status_code}")

if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    checks = {
        "tarjeta-como-elegir-texto": ID_TARJETA in html,
        "tarjeta-guia-certificados": "tarjeta-guia-certificados" in html,
    }
    for check, resultado in checks.items():
        print(f"    [{'OK' if resultado else 'FAIL'}] {check}")

u.delete()

print()
print("=" * 78)
print("*** TARJETA CATALOGO INSTALADA ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/lectura/")
print()
print("La pagina tendra 2 tarjetas:")
print("  1. Guia de certificados (ya existente)")
print("  2. Como elegir un texto (nueva)")