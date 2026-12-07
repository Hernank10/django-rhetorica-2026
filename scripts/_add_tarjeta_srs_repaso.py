"""
Tarjeta contextual para /estudiante/srs/repaso/ (SRS SM-2 de estudiante).
Explica el algoritmo SuperMemo 2, el flujo verificar → calificar,
y como aprovechar las estadisticas. Regex robusto. Idempotente.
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
print("TARJETA CONTEXTUAL EN /estudiante/srs/repaso/")
print("=" * 78)

# ── 1. Resolve URL ─────────────────────────────────────────────
try:
    match = resolve("/estudiante/srs/repaso/")
except Exception as e:
    print(f"[FAIL] No se resuelve: {e}")
    sys.exit(1)

print(f"\n[1] URL /estudiante/srs/repaso/")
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
ID_TARJETA = "tarjeta-sm2-repaso"
if ID_TARJETA in content:
    print(f"\n[3] [SKIP] La tarjeta ya existe")
    sys.exit(0)

# ── 4. Verificar URLs ────────────────────────────────────────
print(f"\n[3] Verificando URLs disponibles:")
urls_ok = {}
candidatos = [
    ("estudiante:srs_estadisticas",   "Estadisticas SRS",   "fa-chart-bar"),
    ("estudiante:mis_estadisticas",   "Mis estadisticas",   "fa-chart-bar"),
    ("estudiante:srs_mis_flashcards", "Mis flashcards",     "fa-clone"),
    ("estudiante:srs",                "Panel SRS",          "fa-brain"),
    ("estudiante:mi_ranking",         "Ranking",            "fa-trophy"),
    ("estudiante:mis_logros",         "Logros",             "fa-medal"),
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
    print(f"\n[4] [FAIL] No se encontro bloque")
    print(f"    Bloques detectados:")
    for m in re.finditer(r"{%\s*block\s+(\w+)", content):
        print(f"      - {m.group(1)}")
    sys.exit(1)

print(f"\n[4] Bloque: '{bloque}'")

# ── 6. Botones ──────────────────────────────────────────────
botones_preferidos = ["Estadisticas SRS", "Mis flashcards", "Ranking"]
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
                        Algoritmo de repeticion espaciada
                    </p>
                    <h5 class="mb-0" style="font-weight: 400; color: #212529;">
                        Como funciona SM-2
                    </h5>
                </div>
                <span class="badge bg-dark rounded-0" style="font-size: 0.7rem;">
                    SuperMemo 2
                </span>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.9rem; line-height: 1.6;">
                <strong>SM-2</strong> es un algoritmo de <em>repeticion espaciada</em>: decide
                <strong>cuando</strong> volver a mostrarte cada flashcard segun lo bien que la recuerdes.
                No es magia: es una formula que ajusta dos variables.
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.85rem;">
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">Facilidad (EF)</div>
                        <div style="color: #212529;">Cuanto te cuesta esta carta (1.3 a 2.5). Sube si aciertas, baja si fallas.</div>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-secondary">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">Intervalo (I)</div>
                        <div style="color: #212529;">Dias hasta la proxima revision. Se multiplica por la facilidad cada vez que aciertas.</div>
                    </div>
                </div>
            </div>

            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>El flujo de cada repaso:</strong>
            </p>

            <ol class="small mb-3 ps-3" style="font-size: 0.82rem;">
                <li><strong>Frente:</strong> ves el concepto (palabra, definicion, etc.) y tratas de recordarlo.</li>
                <li><strong>Verificar:</strong> pulsas "verificar" para ver la respuesta detras.</li>
                <li><strong>Calificar:</strong> evaluas tu desempeno honestamente (No / Casi / Si, o una escala 0-5).</li>
                <li><strong>Sistema calcula:</strong> nueva facilidad + nuevo intervalo + proxima fecha.</li>
                <li><strong>Proxima revision:</strong> la carta reaparece cuando toca. Si la dominas, en semanas; si fallas, en horas.</li>
            </ol>

            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Regla de oro:</strong> calificate con honestidad.
            </p>
            <ul class="small mb-3 ps-3" style="font-size: 0.82rem;">
                <li>Si dices "la sabia" pero no la sabias, el intervalo se alarga <strong>demasiado</strong> y la olvidas.</li>
                <li>Si dices "no la sabia" pero si la sabias, la carta aparece <strong>demasiado pronto</strong> y pierdes tiempo.</li>
                <li>SM-2 se optimiza con <strong>calificaciones honestas</strong>, no optimistas.</li>
            </ul>

            <hr style="margin: 1rem 0;">

            <p class="text-secondary mb-3" style="font-size: 0.85rem;">
                <i class="fas fa-lightbulb text-warning me-1"></i>
                <em>Una sesion de SRS ideal dura <strong>10-20 minutos</strong>. Si tienes 50+ pendientes,
                no los repases todos de golpe: haz tandas de 20 y vuelve mas tarde.
                La constancia diaria importa mas que las sesiones maratonianas.</em>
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
print(f"\n[7] Test client /estudiante/srs/repaso/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_srs_repaso", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_srs_repaso", password="Test1234!")
r = c.get("/estudiante/srs/repaso/")
print(f"    /estudiante/srs/repaso/ -> {r.status_code}")
if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    if ID_TARJETA in html:
        print(f"    [OK] Tarjeta aparece")
    else:
        print(f"    [WARN] Tarjeta NO aparece (bloque no renderizado)")
elif r.status_code in (301, 302):
    print(f"    [INFO] Redirige a {r.url} (puede requerir flashcards creadas)")

u.delete()

print()
print("=" * 78)
print("*** TARJETA INSTALADA EN /estudiante/srs/repaso/ ***")
print("=" * 78)