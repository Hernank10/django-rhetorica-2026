"""
Tarjeta contextual para /estudiante/srs/estadisticas/.
Explica las metricas SRS (facilidad, intervalos, retencion, madurez),
como interpretar los graficos y como construir habito.

Idempotente: si ya existe 'tarjeta-srs-estadisticas-info', no hace nada.
"""
import os
import re
import sys
import inspect
import subprocess
from pathlib import Path

print("=" * 78)
print("TARJETA CONTEXTUAL EN /estudiante/srs/estadisticas/")
print("=" * 78)

# ── 1. Resolve URL ──────────────────────────────────────────
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django
django.setup()

from django.urls import resolve, reverse, NoReverseMatch

try:
    match = resolve("/estudiante/srs/estadisticas/")
    print(f"\n[1] URL /estudiante/srs/estadisticas/")
    print(f"    view:      {match.func.__name__}")
    print(f"    name:      {match.url_name}")
    print(f"    namespace: {match.namespace or '(vacio)'}")
except Exception as e:
    print(f"[FAIL] No se resuelve: {e}")
    sys.exit(1)

# ── 2. Find template (regex robusto) ────────────────────────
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
except Exception as e:
    print(f"    (no se pudo leer: {e})")
    renders = []

if not renders:
    print(f"\n[2] [FAIL] No se detecto template")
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
ID_NUEVA = "tarjeta-srs-estadisticas-info"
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
    ("srs_repaso",              "Repasar ahora",       "fa-play-circle"),
    ("estudiante:ranking",      "Ver ranking",         "fa-trophy"),
    ("estudiante:logros",       "Mis logros",          "fa-medal"),
    ("lectura:flashcards_lectura", "Flashcards lectura", "fa-layer-group"),
    ("estudiante:estadisticas", "Estadisticas lectura", "fa-chart-line"),
]

for name, label, icon in candidatos:
    try:
        url = reverse(name)
        print(f"    [OK]   {name:<32} -> {url}")
        urls_ok[label] = (name, icon)
    except NoReverseMatch:
        print(f"    [FAIL] {name:<32}")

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
botones_preferidos = ["Repasar ahora", "Mis logros", "Ver ranking"]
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
# OJO: usar <!-- --> en lugar de {# #} dentro de f-string
tarjeta = f"""

    <div class="card mb-4 shadow-sm" id="{ID_NUEVA}"
         style="border: 1px solid #dee2e6; border-left: 4px solid #0dcaf0;">
        <div class="card-body">
            <div class="d-flex justify-content-between align-items-start mb-3">
                <div>
                    <p class="text-uppercase mb-1" style="font-size: 0.7rem; letter-spacing: 0.1em; color: #6c757d;">
                        Panel de analisis SRS
                    </p>
                    <h5 class="mb-0" style="color: #212529;">
                        <i class="fas fa-chart-bar text-info"></i> Como leer tus estadisticas SRS
                    </h5>
                </div>
                <span class="badge bg-info text-dark rounded-0" style="font-size: 0.7rem;">
                    SM-2
                </span>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.9rem; line-height: 1.6;">
                Este panel te muestra el <strong>estado de tu memoria a largo plazo</strong>.
                No mide cuanto estudias: mide <em>cuanto retienes</em>. Un SRS sano
                tiene <strong>pocas tarjetas vencidas</strong>, <strong>facilidad creciente</strong>
                e <strong>intervalos que se alargan</strong> con el tiempo.
            </p>

            <!-- Metricas principales -->
            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Las 4 metricas clave:</strong>
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.82rem;">
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-info bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-clone"></i> Total flashcards
                        </div>
                        <p class="mb-0">
                            Cuantas tarjetas tienes creadas. Crece cuando anades vocabulario o conceptos nuevos.
                            <strong>Objetivo:</strong> 10-20 por cada tema que estudies.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-info bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-redo"></i> Reviews
                        </div>
                        <p class="mb-0">
                            Cuantas veces has repasado (en total). Es la metrica mas importante:
                            <strong>sin reviews no hay memoria</strong>. Lo ideal es 20-50 por dia.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-warning bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-hourglass-half"></i> Pendientes hoy
                        </div>
                        <p class="mb-0">
                            Tarjetas vencidas (a repasar hoy). <strong>Objetivo: 0 al final del dia.</strong>
                            Si sube constantemente, tu backlog esta creciendo.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-success bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-balance-scale"></i> Facilidad promedio
                        </div>
                        <p class="mb-0">
                            Media del factor EF (1.3 a 2.5). <strong>Rango sano: 2.0-2.4.</strong>
                            Si baja de 2.0, hay tarjetas que te cuestan demasiado.
                        </p>
                    </div>
                </div>
            </div>

            <!-- Graficos -->
            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Como interpretar los graficos:</strong>
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.82rem;">
                <div class="col-12 col-md-4">
                    <div class="p-2 border-start border-2 border-secondary bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-chart-pie"></i> Madurez SM-2
                        </div>
                        <p class="mb-0">
                            Distribucion por estado:
                            <strong>nueva</strong> (nunca vista),
                            <strong>en repaso</strong> (aprendiendo),
                            <strong>dominada</strong> (intervalo &gt; 21 dias).
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-4">
                    <div class="p-2 border-start border-2 border-secondary bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-chart-bar"></i> Facilidad e intervalos
                        </div>
                        <p class="mb-0">
                            Histograma del factor EF y de los dias hasta la proxima revision.
                            <strong>Intervalos largos = buena senal</strong>.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-4">
                    <div class="p-2 border-start border-2 border-secondary bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-chart-line"></i> Retencion (4 semanas)
                        </div>
                        <p class="mb-0">
                            Porcentaje de aciertos en las ultimas 4 semanas.
                            <strong>&gt; 85%</strong>: vas bien. <strong>&lt; 70%</strong>: hay que repasar mas.
                        </p>
                    </div>
                </div>
            </div>

            <div class="alert alert-info mb-3" style="font-size: 0.82rem;">
                <strong><i class="fas fa-question-circle"></i> Si todas las metricas estan a 0:</strong>
                <p class="mb-0 mt-1">
                    Significa que aun no has empezado a usar el SRS. Anade tu primera flashcard
                    (desde <strong>Flashcards lectura</strong> o desde el panel de estudiante)
                    y empieza a repasar. Con 5-10 minutos al dia, en una semana veras
                    los primeros numeros.
                </p>
            </div>

            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Habitos de un SRS sano:</strong>
            </p>

            <ul class="small mb-3 ps-3" style="font-size: 0.82rem;">
                <li><strong>Constancia &gt; cantidad.</strong> 10 min/dia es mejor que 2h los sabados.</li>
                <li><strong>Pocas tarjetas nuevas por dia.</strong> 5-10 nuevas/dia es el ritmo saludable.</li>
                <li><strong>Calificate honestamente.</strong> Si dices "la sabia" sin saberla, el intervalo se alarga de mas.</li>
                <li><strong>No dejes acumular pendientes.</strong> Si un dia no puedes, al dia siguiente haz 5 min extra.</li>
                <li><strong>Revisa cada domingo.</strong> Esta pagina te dice si vas bien o necesitas ajustar el ritmo.</li>
            </ul>

            <hr style="margin: 1rem 0;">

            <p class="text-secondary mb-3" style="font-size: 0.82rem;">
                <i class="fas fa-lightbulb text-warning me-1"></i>
                <em>La <strong>facilidad promedio</strong> es tu mejor indicador global.
                Si baja, tus tarjetas son demasiado dificiles (dividelas en dos).
                Si sube, estas madurando: el algoritmo te muestra cada vez menos.</em>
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
print(f"\n[9] Test client /estudiante/srs/estadisticas/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_srs_est", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_srs_est", password="Test1234!")
r = c.get("/estudiante/srs/estadisticas/")
print(f"    /estudiante/srs/estadisticas/ -> {r.status_code}")

if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    checks = {
        "tarjeta-srs-estadisticas-info": ID_NUEVA in html,
        "explica pendientes": "Pendientes hoy" in html,
        "explica facilidad": "facilidad" in html.lower(),
        "explica retencion": "Retencion" in html or "Retención" in html,
        "explica madurez": "Madurez" in html or "madurez" in html,
        "boton repasar": "Repasar ahora" in html,
    }
    for check, resultado in checks.items():
        print(f"    [{'OK' if resultado else 'FAIL'}] {check}")

u.delete()

print()
print("=" * 78)
print("*** TARJETA CONTEXTUAL INSTALADA ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/estudiante/srs/estadisticas/")