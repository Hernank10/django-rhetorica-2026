"""
Tarjeta contextual para /sintaxis/parafrasis/registro/ (Parafrasis de Registro).
Explica el concepto de registro linguistico, el espectro formal/coloquial
y como interpretar el balance. Regex robusto. Idempotente.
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
print("TARJETA CONTEXTUAL EN /sintaxis/parafrasis/registro/")
print("=" * 78)

# ── 1. Resolve URL ─────────────────────────────────────────────
try:
    match = resolve("/sintaxis/parafrasis/registro/")
except Exception as e:
    print(f"[FAIL] No se resuelve: {e}")
    sys.exit(1)

print(f"\n[1] URL /sintaxis/parafrasis/registro/")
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
ID_TARJETA = "tarjeta-registro-linguistico"
if ID_TARJETA in content:
    print(f"\n[3] [SKIP] La tarjeta ya existe")
    sys.exit(0)

# ── 4. Verificar URLs ────────────────────────────────────────
print(f"\n[3] Verificando URLs disponibles:")
urls_ok = {}
candidatos = [
    ("sintaxis:indice",       "Sintaxis",            "fa-sitemap"),
    ("gramatica:indice",      "Gramatica",           "fa-spell-check"),
    ("ver_tecnicas",          "Tecnicas",            "fa-list-check"),
    ("biblioteca",            "Ejercicios",          "fa-dumbbell"),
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
    print(f"\n[4] [FAIL] No se encontro bloque")
    print(f"    Bloques detectados:")
    for m in re.finditer(r"{%\s*block\s+(\w+)", content):
        print(f"      - {m.group(1)}")
    sys.exit(1)

print(f"\n[4] Bloque: '{bloque}'")

# ── 6. Botones ──────────────────────────────────────────────
botones_preferidos = ["Sintaxis", "Tecnicas", "Ejercicios"]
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
                        Herramienta de analisis
                    </p>
                    <h5 class="mb-0" style="font-weight: 400; color: #212529;">
                        Que es el registro linguistico
                    </h5>
                </div>
                <span class="badge bg-dark rounded-0" style="font-size: 0.7rem;">
                    Balance formal / coloquial
                </span>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.9rem; line-height: 1.6;">
                El <strong>registro</strong> es el nivel de formalidad del lenguaje segun el contexto
                y la relacion entre hablantes. Una misma idea puede expresarse en distintos registros
                sin cambiar su significado. Esta herramienta detecta el registro de un texto y
                evalua tu parafrasis.
            </p>

            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Espectro de registro:</strong>
            </p>

            <div class="p-2 mb-3" style="background: linear-gradient(to right, #f8f9fa, #e9ecef); border-radius: 0.25rem;">
                <div class="d-flex justify-content-between" style="font-size: 0.7rem; color: #6c757d;">
                    <span>Muy formal</span>
                    <span>Formal</span>
                    <span>Neutro</span>
                    <span>Coloquial</span>
                    <span>Muy coloquial</span>
                </div>
                <div class="d-flex justify-content-between mt-1" style="font-size: 0.75rem; color: #212529;">
                    <span><em>Usted</em></span>
                    <span><em>Tú</em></span>
                    <span><em>Vos</em></span>
                    <span><em>Ché</em></span>
                </div>
            </div>

            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Marcadores que cambian el registro:</strong>
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.8rem;">
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">Lexico</div>
                        <div style="color: #212529;"><em>Vehiculo / coche / carro / auto</em></div>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">Pronombres</div>
                        <div style="color: #212529;"><em>Usted / tú / vos / sumerce</em></div>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">Verbos</div>
                        <div style="color: #212529;"><em>Posee / tiene / tiene / hay</em></div>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">Conectores</div>
                        <div style="color: #212529;"><em>Sin embargo / pero / aunque</em></div>
                    </div>
                </div>
            </div>

            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Como interpretar el balance:</strong>
            </p>
            <ul class="small mb-3 ps-3" style="font-size: 0.82rem;">
                <li><strong>Balance equilibrado</strong>: parafrasis correcta (mismo nivel de formalidad).</li>
                <li><strong>Desplazamiento leve</strong>: cambio de registro controlado (util para practicar).</li>
                <li><strong>Desplazamiento fuerte</strong>: cambio radical de registro (cuidado con el significado).</li>
            </ul>

            <hr style="margin: 1rem 0;">

            <p class="text-secondary mb-3" style="font-size: 0.85rem;">
                <i class="fas fa-lightbulb text-warning me-1"></i>
                <em>El registro no es "mejor" o "peor": es <strong>adecuado o inadecuado</strong> al contexto.
                Un texto formal en una conversacion informal suena rigido; un texto coloquial en un informe
                academico suena poco profesional.</em>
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
print(f"\n[7] Test client /sintaxis/parafrasis/registro/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_registro", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
r = c.get("/sintaxis/parafrasis/registro/")
print(f"    /sintaxis/parafrasis/registro/ -> {r.status_code}")
if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    if ID_TARJETA in html:
        print(f"    [OK] Tarjeta aparece")
    else:
        print(f"    [WARN] Tarjeta NO aparece (bloque no renderizado)")

u.delete()

print()
print("=" * 78)
print("*** TARJETA INSTALADA ***")
print("=" * 78)