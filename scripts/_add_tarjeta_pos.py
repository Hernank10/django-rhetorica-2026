"""
Tarjeta contextual para /pos/ (Analizador morfosintactico).
Explica que es POS, las categorias principales, y conecta con
sintaxis/gramatica/tecnicas. Auto-detecta template. Idempotente.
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
print("TARJETA CONTEXTUAL EN /pos/")
print("=" * 78)

# ── 1. Resolve URL ─────────────────────────────────────────────
try:
    match = resolve("/pos/")
except Exception as e:
    print(f"[FAIL] No se resuelve /pos/: {e}")
    sys.exit(1)

print(f"\n[1] URL /pos/")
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
ID_TARJETA = "tarjeta-que-es-pos"
if ID_TARJETA in content:
    print(f"\n[3] [SKIP] La tarjeta ya existe en {tpl_path.name}")
    sys.exit(0)

# ── 4. Verificar URLs ────────────────────────────────────────
print(f"\n[3] Verificando URLs disponibles:")
urls_ok = {}
candidatos = [
    ("sintaxis:indice",       "Sintaxis",            "fa-sitemap"),
    ("gramatica:indice",      "Gramatica",           "fa-spell-check"),
    ("ver_tecnicas",          "Tecnicas",            "fa-list-check"),
    ("biblioteca",            "Ejercicios",          "fa-dumbbell"),
    ("lectura:flashcards_lectura", "Flashcards",     "fa-layer-group"),
]

for name, label, icon in candidatos:
    try:
        url = reverse(name)
        print(f"    [OK]   {name:<30} -> {url}")
        urls_ok[label] = (name, icon)
    except NoReverseMatch:
        print(f"    [FAIL] {name:<30}")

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
botones_preferidos = ["Sintaxis", "Gramatica", "Tecnicas"]
botones = [b for b in botones_preferidos if b in urls_ok]

if not botones:
    print(f"\n[5] [FAIL] Ningun boton resuelve")
    sys.exit(1)

botones_html = "\n".join([
    f'''                    <a href="{{% url '{urls_ok[b][0]}' %}}" class="btn btn-sm btn-outline-dark">
                        <i class="fas {urls_ok[b][1]}"></i> {b}
                    </a>'''
    for b in botones
])

# ── 7. Construir tarjeta ────────────────────────────────────
# Estilo academico sobrio: borde lateral oscuro, serif, tabla compacta de POS
tarjeta = f"""

    <div class="card mb-4 shadow-sm" id="{ID_TARJETA}"
         style="border: 1px solid #dee2e6; border-left: 4px solid #212529;">
        <div class="card-body" style="font-family: Georgia, 'Times New Roman', serif;">
            <div class="d-flex justify-content-between align-items-start mb-3">
                <div>
                    <p class="text-uppercase mb-1" style="font-size: 0.7rem; letter-spacing: 0.1em; color: #6c757d;">
                        Herramienta de analisis
                    </p>
                    <h5 class="mb-0" style="font-weight: 400; color: #212529;">
                        Que es el etiquetado POS
                    </h5>
                </div>
                <span class="badge bg-dark rounded-0" style="font-size: 0.7rem;">
                    spaCy · es_core_news
                </span>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.9rem; line-height: 1.6;">
                <strong>POS</strong> (<em>Part of Speech</em>) es la clasificacion gramatical de cada palabra
                segun su funcion en la oracion. Esta herramienta usa <strong>spaCy</strong> para etiquetar
                cada token en tiempo real, mostrando su categoria y distribucion estadistica.
            </p>

            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Categorias principales que detecta:</strong>
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.8rem;">
                <div class="col-6 col-md-3">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">NOUN</div>
                        <div style="color: #212529;">Sustantivos</div>
                    </div>
                </div>
                <div class="col-6 col-md-3">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">VERB</div>
                        <div style="color: #212529;">Verbos</div>
                    </div>
                </div>
                <div class="col-6 col-md-3">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">ADJ</div>
                        <div style="color: #212529;">Adjetivos</div>
                    </div>
                </div>
                <div class="col-6 col-md-3">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">ADV</div>
                        <div style="color: #212529;">Adverbios</div>
                    </div>
                </div>
                <div class="col-6 col-md-3">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">DET</div>
                        <div style="color: #212529;">Determinantes</div>
                    </div>
                </div>
                <div class="col-6 col-md-3">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">PRON</div>
                        <div style="color: #212529;">Pronombres</div>
                    </div>
                </div>
                <div class="col-6 col-md-3">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">ADP</div>
                        <div style="color: #212529;">Preposiciones</div>
                    </div>
                </div>
                <div class="col-6 col-md-3">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">CCONJ</div>
                        <div style="color: #212529;">Conjunciones</div>
                    </div>
                </div>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.85rem;">
                <i class="fas fa-lightbulb text-warning me-1"></i>
                <em>Prueba frases como <code>Juan estudia matematicas en su casa</code>
                para ver como spaCy segmenta y etiqueta cada palabra. La distribucion POS
                (arriba a la derecha) te dice si tu texto es muy nominal (sustantivos)
                o muy verbal (verbos).</em>
            </p>

            <hr style="margin: 1rem 0;">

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

pos_fin = pos + len(marker)
content = content[:pos_fin] + tarjeta + content[pos_fin:]

tpl_path.write_text(content, encoding="utf-8")
print(f"\n[6] [OK] Tarjeta insertada. Nuevo tamano: {len(content)} bytes")

# ── 9. Verificar ────────────────────────────────────────────
print(f"\n[7] Verificando manage.py check:")
r = subprocess.run([sys.executable, "manage.py", "check"], capture_output=True, text=True)
if r.returncode != 0:
    print(f"    [FAIL] {r.stdout}")
    sys.exit(1)
print("    [OK] pasa")

# ── 10. Test client ─────────────────────────────────────────
print(f"\n[8] Test client /pos/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_pos", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()

# Sin login (vista publica)
r = c.get("/pos/")
print(f"    /pos/ (sin login) -> {r.status_code}")
if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    if ID_TARJETA in html:
        print(f"    [OK] Tarjeta aparece sin login")

# Con login
c.login(username="test_pos", password="Test1234!")
r2 = c.get("/pos/")
print(f"    /pos/ (con login) -> {r2.status_code}")
if r2.status_code == 200:
    html = r2.content.decode("utf-8", errors="replace")
    if ID_TARJETA in html:
        print(f"    [OK] Tarjeta aparece con login")
    else:
        print(f"    [WARN] Tarjeta NO aparece (bloque no renderizado)")

u.delete()

print()
print("=" * 78)
print("*** TARJETA INSTALADA EN /pos/ ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/pos/")