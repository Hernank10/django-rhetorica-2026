"""
Tarjeta contextual para /redaccion/ (Taller de Redaccion).
Explica como funciona el taller (evaluacion morfosintactica automatica)
y conecta con el catalogo de 120 tecnicas. Regex robusto. Idempotente.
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
print("TARJETA CONTEXTUAL EN /redaccion/")
print("=" * 78)

# ── 1. Resolve URL ─────────────────────────────────────────────
try:
    match = resolve("/redaccion/")
except Exception as e:
    print(f"[FAIL] No se resuelve /redaccion/: {e}")
    sys.exit(1)

print(f"\n[1] URL /redaccion/")
print(f"    view:      {match.func.__name__}")
print(f"    name:      {match.url_name or '—'}")
print(f"    namespace: {match.namespace or '—'}")

# ── 2. Find template (regex robusto) ──────────────────────────
try:
    src = inspect.getsource(match.func)
    renders = re.findall(
        r'render\s*\(\s*request\s*,\s*["\']([^"\']+)["\']',
        src,
        re.DOTALL
    )
    if not renders:
        renders = re.findall(
            r'(?:TemplateResponse|render_to_string)\s*\(\s*(?:request\s*,\s*)?["\']([^"\']+)["\']',
            src,
            re.DOTALL
        )
except Exception as e:
    print(f"    (no se pudo leer: {e})")
    renders = []

if not renders:
    print(f"\n[2] [FAIL] No se detecto template")
    print(f"    Fuente:")
    for line in src.split("\n")[:20]:
        print(f"      {line}")
    sys.exit(1)

tpl_path = None
for r in renders:
    for prefix in ["core/templates/", ""]:
        p = Path(prefix + r) if prefix else Path(r)
        if p.exists():
            tpl_path = p
            break
    if tpl_path:
        break

if not tpl_path:
    print(f"\n[2] [FAIL] Template no existe: {renders}")
    sys.exit(1)

content = tpl_path.read_text(encoding="utf-8")
print(f"\n[2] Template: {tpl_path}")
print(f"    Tamano: {len(content)} bytes")

# ── 3. Idempotencia ──────────────────────────────────────────
ID_TARJETA = "tarjeta-taller-redaccion"
if ID_TARJETA in content:
    print(f"\n[3] [SKIP] La tarjeta ya existe")
    sys.exit(0)

# ── 4. Verificar URLs ────────────────────────────────────────
print(f"\n[3] Verificando URLs disponibles:")
urls_ok = {}
candidatos = [
    ("redaccion_tecnicas",     "Tecnicas redaccion",  "fa-list-check"),
    ("sintaxis:indice",        "Sintaxis",            "fa-sitemap"),
    ("gramatica:indice",       "Gramatica",           "fa-spell-check"),
    ("biblioteca",             "Biblioteca ejercicios","fa-dumbbell"),
    ("ver_tecnicas",           "Tecnicas",            "fa-list-check"),
]

for name, label, icon in candidatos:
    try:
        url = reverse(name)
        print(f"    [OK]   {name:<28} -> {url}")
        urls_ok[label] = (name, icon)
    except NoReverseMatch:
        print(f"    [FAIL] {name:<28}")

# ── 5. Detectar bloque ───────────────────────────────────────
bloque = None
for b in ["panel", "content", "main", "contenido"]:
    if f"{{% block {b} %}}" in content:
        bloque = b
        break

if not bloque:
    print(f"\n[4] [FAIL] No se encontro bloque")
    print(f"    Bloques detectados:")
    for m in re.finditer(r"{%\s*block\s+(\w+)", content):
        print(f"      - {m.group(1)}")
    sys.exit(1)

print(f"\n[4] Bloque: '{bloque}'")

# ── 6. Botones ──────────────────────────────────────────────
botones_preferidos = ["Tecnicas redaccion", "Biblioteca ejercicios", "Sintaxis"]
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

# ── 7. Tarjeta academica ────────────────────────────────────
tarjeta = f"""

    <div class="card mb-4 shadow-sm" id="{ID_TARJETA}"
         style="border: 1px solid #dee2e6; border-left: 4px solid #212529;">
        <div class="card-body" style="font-family: Georgia, 'Times New Roman', serif;">
            <div class="d-flex justify-content-between align-items-start mb-3">
                <div>
                    <p class="text-uppercase mb-1" style="font-size: 0.7rem; letter-spacing: 0.1em; color: #6c757d;">
                        Taller de escritura
                    </p>
                    <h5 class="mb-0" style="font-weight: 400; color: #212529;">
                        Como funciona este taller
                    </h5>
                </div>
                <span class="badge bg-dark rounded-0" style="font-size: 0.7rem;">
                    Evaluacion automatica
                </span>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.9rem; line-height: 1.6;">
                Este taller pone a prueba tu <strong>redaccion</strong> con ejercicios que se evaluan
                <strong>morfosintacticamente</strong>: el sistema analiza la estructura de tus oraciones
                (sujeto, verbo, objeto, concordancia) y te da retroalimentacion objetiva, no solo
                "bien" o "mal".
            </p>

            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Que se evalua en cada ejercicio:</strong>
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.8rem;">
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">Estructura</div>
                        <div style="color: #212529;">Sujeto + verbo + objeto coherentes</div>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">Concordancia</div>
                        <div style="color: #212529;">Genero, numero y persona</div>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">Sintaxis</div>
                        <div style="color: #212529;">Orden y dependencias de la oracion</div>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">Registro</div>
                        <div style="color: #212529;">Formalidad adecuada al contexto</div>
                    </div>
                </div>
            </div>

            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Como aprovechar el taller:</strong>
            </p>
            <ol class="small mb-3 ps-3" style="font-size: 0.82rem;">
                <li>Estudia la tecnica primero en el <strong>catalogo de tecnicas de redaccion</strong> (120 tecnicas).</li>
                <li>Vuelve al taller y elige un ejercicio del tipo que practicaste.</li>
                <li>Escribe tu respuesta y revisa el feedback morfosintactico.</li>
                <li>Si fallas, vuelve a la tecnica: cada error apunta a un concepto.</li>
            </ol>

            <hr style="margin: 1rem 0;">

            <p class="text-secondary mb-3" style="font-size: 0.85rem;">
                <i class="fas fa-info-circle me-1"></i>
                <em>No hay ejercicios disponibles ahora mismo. Mientras tanto puedes
                <strong>explorar el catalogo de tecnicas</strong> o practicar con la
                <strong>biblioteca de ejercicios</strong>.</em>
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
pos_fin = pos + len(marker)
content = content[:pos_fin] + tarjeta + content[pos_fin:]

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
print(f"\n[7] Test client /redaccion/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_redaccion", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_redaccion", password="Test1234!")
r = c.get("/redaccion/")
print(f"    /redaccion/ -> {r.status_code}")
if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    if ID_TARJETA in html:
        print(f"    [OK] Tarjeta aparece")
    else:
        print(f"    [WARN] Tarjeta NO aparece (bloque no renderizado)")

u.delete()

print()
print("=" * 78)
print("*** TARJETA INSTALADA EN /redaccion/ ***")
print("=" * 78)