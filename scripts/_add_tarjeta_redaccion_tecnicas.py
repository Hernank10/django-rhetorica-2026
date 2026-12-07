"""
Tarjeta contextual para /redaccion/tecnicas/ (catalogo de 120 tecnicas).
Explica la organizacion por tipo/nivel, la diferencia oracion vs parrafo
y conecta con el taller, sintaxis, biblioteca y flashcards.

Idempotente: si ya existe 'tarjeta-redaccion-tecnicas-info', no hace nada.
"""
import os
import re
import sys
import inspect
import subprocess
from pathlib import Path

print("=" * 78)
print("TARJETA CONTEXTUAL EN /redaccion/tecnicas/")
print("=" * 78)

# ── 1. Resolve URL ──────────────────────────────────────────
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django
django.setup()

from django.urls import resolve, reverse, NoReverseMatch

try:
    match = resolve("/redaccion/tecnicas/")
    print(f"\n[1] URL /redaccion/tecnicas/")
    print(f"    view:      {match.func.__name__}")
    print(f"    name:      {match.url_name}")
    print(f"    namespace: {match.namespace or '(vacio)'}")
except Exception as e:
    print(f"[FAIL] No se resuelve: {e}")
    sys.exit(1)

# ── 2. Find template ────────────────────────────────────────
try:
    src = inspect.getsource(match.func)
    renders = re.findall(
        r'render\s*\(\s*request\s*,\s*["\']([^"\']+)["\']',
        src, re.DOTALL
    )
    if not renders:
        renders = re.findall(
            r'(?:TemplateResponse|render_to_string)\s*\(\s*(?:request\s*,\s*)?["\']([^"\']+)["\']',
            src, re.DOTALL
        )
except Exception:
    renders = []

if not renders:
    print(f"\n[2] [FAIL] No se detecto template")
    print(f"    Fuente de la vista:")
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

# ── 3. Idempotencia ─────────────────────────────────────────
ID_NUEVA = "tarjeta-redaccion-tecnicas-info"
ID_VIEJA = "tarjeta-guia-certificados"

if ID_NUEVA in content:
    print(f"\n[3] [SKIP] La tarjeta ya existe")
    sys.exit(0)

# ── 4. Remover tarjeta vieja (si existe) ────────────────────
if ID_VIEJA in content:
    print(f"\n[4] Removiendo tarjeta vieja...")
    idx = content.find(f'id="{ID_VIEJA}"')
    if idx != -1:
        inicio = content.rfind("<div", 0, idx)
        depth = 0
        i = inicio
        cierre = -1
        while i < len(content):
            if content[i:i+4] == "<div":
                depth += 1
                i += 4
            elif content[i:i+6] == "</div":
                depth -= 1
                if depth == 0:
                    cierre = i + 6
                    break
                i += 6
            else:
                i += 1
        if cierre > 0:
            bloque = content[inicio:cierre]
            if "Guia de certificados" in bloque or "Guía de certificados" in bloque:
                content = content[:inicio] + content[cierre:]
                print(f"    [OK] Eliminada ({len(bloque)} bytes)")

# ── 5. Verificar URLs ──────────────────────────────────────
print(f"\n[5] Verificando URLs disponibles:")
urls_ok = {}
candidatos = [
    ("redaccion_tecnicas",        "Catalogo tecnicas",    "fa-list-check"),
    ("biblioteca",                "Biblioteca ejercicios","fa-dumbbell"),
    ("sintaxis:indice",           "Sintaxis",             "fa-sitemap"),
    ("ver_tecnicas",              "Tecnicas lectura",     "fa-book"),
    ("lectura:flashcards_lectura","Flashcards",           "fa-layer-group"),
]

for name, label, icon in candidatos:
    try:
        url = reverse(name)
        print(f"    [OK]   {name:<30} -> {url}")
        urls_ok[label] = (name, icon)
    except NoReverseMatch:
        print(f"    [FAIL] {name:<30}")

if not urls_ok:
    print(f"\n[6] [FAIL] Ninguna URL resuelve")
    sys.exit(1)

# ── 6. Detectar bloque ────────────────────────────────────
bloque = None
for b in ["content", "panel", "main", "contenido"]:
    if f"{{% block {b} %}}" in content:
        bloque = b
        break

if not bloque:
    print(f"\n[6] [FAIL] No se encontro bloque")
    print(f"    Bloques detectados:")
    for m in re.finditer(r"{%\s*block\s+(\w+)", content):
        print(f"      - {m.group(1)}")
    sys.exit(1)

print(f"\n[6] Bloque: '{bloque}'")

# ── 7. Botones ────────────────────────────────────────────
botones_preferidos = ["Biblioteca ejercicios", "Sintaxis", "Flashcards"]
botones = [b for b in botones_preferidos if b in urls_ok]

if not botones:
    botones = list(urls_ok.keys())[:3]

botones_html = "\n".join([
    f'''                    <a href="{{% url '{urls_ok[b][0]}' %}}" class="btn btn-sm btn-dark">
                        <i class="fas {urls_ok[b][1]}"></i> {b}
                    </a>'''
    for b in botones
])

# ── 8. Tarjeta contextual ────────────────────────────────
tarjeta = f"""

    <div class="card mb-4 shadow-sm" id="{ID_NUEVA}"
         style="border: 1px solid #dee2e6; border-left: 4px solid #6c757d;">
        <div class="card-body" style="font-family: Georgia, 'Times New Roman', serif;">
            <div class="d-flex justify-content-between align-items-start mb-3">
                <div>
                    <p class="text-uppercase mb-1" style="font-size: 0.7rem; letter-spacing: 0.1em; color: #6c757d;">
                        Catalogo de tecnicas
                    </p>
                    <h5 class="mb-0" style="font-weight: 400; color: #212529;">
                        Tecnicas de redaccion: como se organizan
                    </h5>
                </div>
                <span class="badge bg-dark rounded-0" style="font-size: 0.7rem;">
                    120 tecnicas
                </span>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.9rem; line-height: 1.6;">
                Cada tecnica trabaja una <strong>estructura sintactica</strong> concreta:
                una oracion, un parrafo, un argumento. El catalogo esta organizado en dos
                dimensiones: por <strong>tipo</strong> (que construyes) y por <strong>nivel</strong>
                (dificultad progresiva).
            </p>

            <!-- Dimension 1: oracion vs parrafo -->
            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>1) Por tipo de construccion:</strong>
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.82rem;">
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-primary bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-sitemap"></i> Oraciones (tecnicas 1-12)
                        </div>
                        <ul class="mb-0 ps-3">
                            <li><strong>Simple</strong> (1-2): sujeto + verbo + objeto</li>
                            <li><strong>Coordinada</strong> (3-5): copulativa, adversativa, disyuntiva</li>
                            <li><strong>Subordinada</strong> (6-10): causal, temporal, condicional, concesiva, final</li>
                            <li><strong>Yuxtapuesta</strong> (11-12): con punto y coma, con comas</li>
                        </ul>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-success bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-paragraph"></i> Parrafos (tecnicas 13-120)
                        </div>
                        <ul class="mb-0 ps-3">
                            <li><strong>Narrativo</strong> (13-14, 21-45): contar historias</li>
                            <li><strong>Descriptivo</strong> (15-16, 46-70): pintar con palabras</li>
                            <li><strong>Expositivo</strong> (19-20, 71-95): explicar ideas</li>
                            <li><strong>Argumentativo</strong> (17-18, 96-120): persuadir</li>
                        </ul>
                    </div>
                </div>
            </div>

            <!-- Dimension 2: niveles -->
            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>2) Por nivel de dificultad:</strong>
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.82rem;">
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-info bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-seedling"></i> Nivel 2 (basico)
                        </div>
                        <p class="mb-0">
                            <strong>20 tecnicas.</strong> Estructuras basicas: oraciones simples,
                            parrafos cortos, ejemplos claros. Punto de partida para quien
                            quiere escribir con claridad.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-warning bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-tree"></i> Nivel 3 (intermedio)
                        </div>
                        <p class="mb-0">
                            <strong>100 tecnicas (T001-T100).</strong> Estructuras complejas:
                            subordinacion avanzada, figuras retoricas, tipos de argumento,
                            exposicion especializada.
                        </p>
                    </div>
                </div>
            </div>

            <!-- Como usar el catalogo -->
            <div class="p-3 mb-3 rounded" style="background-color: #f8f9fa; border-left: 3px solid #6c757d;">
                <div class="text-uppercase mb-2" style="font-size: 0.7rem; color: #6c757d; letter-spacing: 0.05em;">
                    <i class="fas fa-compass"></i> Como usar el catalogo
                </div>
                <ol class="mb-0 ps-3" style="font-size: 0.82rem;">
                    <li class="mb-1">
                        <strong>Filtra por tipo</strong> si quieres practicar algo concreto
                        (ej. "solo parrafos argumentativos").
                    </li>
                    <li class="mb-1">
                        <strong>Filtra por nivel</strong> si estas empezando (Nivel 2) o ya
                        tienes base (Nivel 3).
                    </li>
                    <li class="mb-1">
                        <strong>Empieza por las primeras</strong> de cada tipo: van de menos
                        a mas complejas dentro de su categoria.
                    </li>
                    <li class="mb-0">
                        <strong>Alterna teoria y practica:</strong> lee la tecnica, luego
                        practica en el taller o en la biblioteca de ejercicios.
                    </li>
                </ol>
            </div>

            <div class="alert alert-light border mb-3" style="font-size: 0.82rem;">
                <strong><i class="fas fa-lightbulb text-warning"></i> La diferencia clave:</strong>
                <p class="mb-0 mt-1">
                    Una <strong>oracion</strong> es una unidad gramatical (sujeto + predicado).
                    Un <strong>parrafo</strong> es una unidad de pensamiento (una idea + su desarrollo).
                    Las primeras 12 tecnicas trabajan la <em>microestructura</em>; las 108 restantes,
                    la <em>macroestructura</em> del texto.
                </p>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.82rem;">
                <i class="fas fa-info-circle me-1"></i>
                <em>Estas tecnicas son la base del taller de redaccion (donde se evaluan
                morfosintacticamente) y de la sintaxis (donde se analiza la estructura).
                Dominar el catalogo es dominar los ladrillos de cualquier texto.</em>
            </p>

            <div class="d-flex gap-2 flex-wrap">
{botones_html}
            </div>
        </div>
    </div>
"""

# ── 9. Insertar ─────────────────────────────────────────
marker = f"{{% block {bloque} %}}"
pos = content.find(marker)
pos_fin = pos + len(marker)
content = content[:pos_fin] + tarjeta + content[pos_fin:]

tpl_path.write_text(content, encoding="utf-8")
print(f"\n[7] [OK] Tarjeta insertada")
print(f"    Nuevo tamano: {len(content)} bytes")

# ── 10. manage.py check ─────────────────────────────────
print(f"\n[8] Verificando manage.py check:")
r = subprocess.run([sys.executable, "manage.py", "check"], capture_output=True, text=True)
if r.returncode != 0:
    print(f"    [FAIL] {r.stdout}")
    sys.exit(1)
print("    [OK] pasa")

# ── 11. Test client ─────────────────────────────────────
print(f"\n[9] Test client /redaccion/tecnicas/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_red_tec", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_red_tec", password="Test1234!")
r = c.get("/redaccion/tecnicas/")
print(f"    /redaccion/tecnicas/ -> {r.status_code}")

if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    checks = {
        "tarjeta-redaccion-tecnicas-info": ID_NUEVA in html,
        "explica 120": "120 tecnicas" in html,
        "explica oracion vs parrafo": "oracion" in html.lower() and "parrafo" in html.lower(),
        "explica niveles": "Nivel 2" in html and "Nivel 3" in html,
        "menciona 4 tipos parrafo": all(t in html.lower() for t in ["narrativo", "descriptivo", "expositivo", "argumentativo"]),
    }
    for check, resultado in checks.items():
        print(f"    [{'OK' if resultado else 'FAIL'}] {check}")

u.delete()

print()
print("=" * 78)
print("*** TARJETA CONTEXTUAL INSTALADA ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/redaccion/tecnicas/")