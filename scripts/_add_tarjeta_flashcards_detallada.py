"""
Tarjeta contextual DETALLADA para /lectura/flashcards/.
Reemplaza la tarjeta basica de 5 pasos por una guia completa:
catalogo vs sesion, metricas, SM-2, botones, filtros, errores.
"""
import os
import re
import sys
import subprocess
from pathlib import Path

TPL = Path("core/templates/core/lectura/flashcards_lectura.html")
ID_NUEVA = "tarjeta-flashcards-detallada"
ID_VIEJA = "tarjeta-como-repasar"  # la anterior de 5 pasos

print("=" * 78)
print("TARJETA DETALLADA EN /lectura/flashcards/")
print("=" * 78)

if not TPL.exists():
    print(f"[FAIL] No existe {TPL}")
    sys.exit(1)

content = TPL.read_text(encoding="utf-8")
print(f"\n[1] Template: {TPL}")
print(f"    Tamano: {len(content)} bytes")

# ── 2. Idempotencia ─────────────────────────────────────────
if ID_NUEVA in content:
    print(f"\n[2] [SKIP] La tarjeta nueva ya existe")
    sys.exit(0)

# ── 3. Remover la tarjeta vieja de 5 pasos ──────────────────
print(f"\n[3] Removiendo tarjeta vieja '{ID_VIEJA}'...")
if ID_VIEJA not in content:
    print("    [INFO] No existe la tarjeta vieja (quizas ya fue reemplazada)")
else:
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
            if "Como repasar con flashcards" in bloque or "Cómo repasar" in bloque:
                content = content[:inicio] + content[cierre:]
                print(f"    [OK] Eliminada ({len(bloque)} bytes)")
            else:
                print(f"    [WARN] El bloque no parece ser la tarjeta vieja")
                print(f"           Inicio: {bloque[:120]}")

# ── 4. Verificar URLs ──────────────────────────────────────
print(f"\n[4] Verificando URLs disponibles:")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django
django.setup()

from django.urls import reverse, NoReverseMatch

urls_ok = {}
candidatos = [
    ("lectura:flashcards_sesion",   "Iniciar sesión de repaso", "fa-play"),
    ("lectura:flashcards_lectura",  "Volver al catálogo",       "fa-th"),
    ("lectura:progreso",            "Mi progreso de lectura",   "fa-chart-line"),
    ("lectura:indice",              "Textos de lectura",        "fa-book-open"),
    ("estudiante:estadisticas",     "Mis estadísticas",         "fa-chart-bar"),
]

for name, label, icon in candidatos:
    try:
        url = reverse(name)
        print(f"    [OK]   {name:<32} -> {url}")
        urls_ok[label] = (name, icon)
    except NoReverseMatch:
        print(f"    [FAIL] {name:<32}")

if len(urls_ok) < 2:
    print(f"\n[5] [FAIL] Muy pocas URLs resuelven")
    sys.exit(1)

# ── 5. Detectar bloque ────────────────────────────────────
bloque = None
for b in ["panel", "content", "main", "contenido"]:
    if f"{{% block {b} %}}" in content:
        bloque = b
        break

if not bloque:
    print(f"\n[5] [FAIL] No se encontro bloque")
    for m in re.finditer(r"{%\s*block\s+(\w+)", content):
        print(f"      - {m.group(1)}")
    sys.exit(1)

print(f"\n[5] Bloque: '{bloque}'")

# ── 6. Botones ────────────────────────────────────────────
botones_preferidos = ["Iniciar sesión de repaso", "Mi progreso de lectura", "Mis estadísticas"]
botones = [b for b in botones_preferidos if b in urls_ok]

botones_html = "\n".join([
    f'''                    <a href="{{% url '{urls_ok[b][0]}' %}}" class="btn btn-sm btn-dark">
                        <i class="fas {urls_ok[b][1]}"></i> {b}
                    </a>'''
    for b in botones
])

# ── 7. Tarjeta detallada ─────────────────────────────────
# OJO: usar <!-- --> en vez de {# #} dentro de f-string
tarjeta = f"""

    <div class="card mb-4 shadow-sm" id="{ID_NUEVA}"
         style="border: 1px solid #dee2e6; border-left: 4px solid #198754;">
        <div class="card-body">
            <div class="d-flex justify-content-between align-items-start mb-3 flex-wrap gap-2">
                <div>
                    <p class="text-uppercase mb-1" style="font-size: 0.7rem; letter-spacing: 0.1em; color: #6c757d;">
                        Guia de repaso
                    </p>
                    <h5 class="mb-0" style="color: #212529;">
                        <i class="fas fa-layer-group text-success"></i> Como funcionan las flashcards
                    </h5>
                </div>
                <span class="badge bg-success rounded-0" style="font-size: 0.7rem;">
                    SM-2 · Repeticion espaciada
                </span>
            </div>

            <!-- 1. Catalogo vs Sesion -->
            <p class="text-secondary mb-2" style="font-size: 0.9rem; line-height: 1.6;">
                Esta pantalla tiene <strong>dos modos</strong> que conviene no confundir:
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.85rem;">
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-secondary bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-th"></i> Catalogo (esta pantalla)
                        </div>
                        <p class="mb-1">
                            <strong>Lista completa</strong> de las 600 tecnicas, con filtros por nivel y proceso.
                        </p>
                        <p class="mb-0 text-muted" style="font-size: 0.78rem;">
                            <em>Util para:</em> ver que hay, elegir una tecnica concreta, consultar el progreso por nivel.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-success bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-play-circle"></i> Sesion (la que hace magia)
                        </div>
                        <p class="mb-1">
                            <strong>Cola dinamica</strong> de las cartas que <em>te toca repasar hoy</em>.
                        </p>
                        <p class="mb-0 text-muted" style="font-size: 0.78rem;">
                            <em>Util para:</em> repasar de verdad. Solo aparecen las vencidas, no todas.
                        </p>
                    </div>
                </div>
            </div>

            <div class="alert alert-light border mb-3" style="font-size: 0.82rem;">
                <strong><i class="fas fa-info-circle text-info"></i> Diferencia en una frase:</strong>
                el <strong>catalogo</strong> te dice <em>que puedes repasar</em>. La <strong>sesion</strong>
                te dice <em>que debes repasar ahora</em>. Estudiar desde el catalogo (una carta suelta) no
                aprovecha el SM-2: el algoritmo necesita saber <em>cuando</em> la calificas.
            </div>

            <!-- 2. Tu estado actual -->
            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Como leer tu estado actual (arriba):</strong>
            </p>

            <div class="p-3 mb-3 rounded" style="background-color: #f8f9fa; border-left: 3px solid #198754;">
                <div class="row g-2" style="font-size: 0.82rem;">
                    <div class="col-12 col-md-4">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-check-circle"></i> Completadas
                        </div>
                        <p class="mb-0">
                            <strong>18 de 100</strong> tecnicas que ya has repasado al menos una vez
                            (no necesariamente dominadas). Sube al calificar en una sesion.
                        </p>
                    </div>
                    <div class="col-12 col-md-4">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-hourglass-half"></i> Pendientes
                        </div>
                        <p class="mb-0">
                            <strong>82</strong> tecnicas sin tocar. Para verlas todas: "Proceso: Todos".
                            Ojo: <em>pendientes</em> no es lo mismo que <em>vencidas</em>.
                        </p>
                    </div>
                    <div class="col-12 col-md-4">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-layer-group"></i> Nivel + Proceso
                        </div>
                        <p class="mb-0">
                            <strong>A1</strong> filtra por nivel MCER. <strong>Todos</strong>
                            filtra por proceso PIRLS (P1-P4). Cambia ambos para elegir el alcance de la sesion.
                        </p>
                    </div>
                </div>
            </div>

            <!-- 3. La carta actual -->
            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Que es la carta que ves debajo:</strong>
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.82rem;">
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-secondary bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-tag"></i> Identificador
                        </div>
                        <p class="mb-0">
                            <strong>P1 A1#15</strong> = Proceso 1 (Localizacion), nivel A1, numero 15.
                            Cada carta tiene su codigo unico.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-info bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-book"></i> "Practica esta tecnica con un texto"
                        </div>
                        <p class="mb-0">
                            <strong>No es un flashcard.</strong> Es un atajo al texto relacionado con
                            esta tecnica. Util para <em>contextualizar</em> antes de repasar, no para sustituir la sesion.
                        </p>
                    </div>
                </div>
            </div>

            <!-- 4. El mensaje SM-2 -->
            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>El mensaje SM-2 ("si no la sabias...") decodificado:</strong>
            </p>

            <div class="p-3 mb-3 rounded" style="background-color: #fff3cd; border-left: 3px solid #ffc107;">
                <p class="mb-2" style="font-size: 0.82rem;">
                    <em>"Si no la sabias, volveras a verla hoy. Si si la sabias, la veras manana."</em>
                </p>
                <p class="mb-0" style="font-size: 0.82rem;">
                    Esto <strong>no es un mensaje real</strong> de tu SRS — es un <strong>ejemplo</strong>
                    de lo que hara el sistema <em>cuando</em> califiques en una sesion. Para activarlo,
                    pulsa <strong>"Iniciar sesion"</strong> y califica con <em>No / Casi / Si</em>.
                </p>
            </div>

            <!-- 5. Los 3 botones de la sesion -->
            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Los 3 botones de la sesion (No / Casi / Si):</strong>
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.82rem;">
                <div class="col-12 col-md-4">
                    <div class="p-2 border-start border-2 border-danger bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-times"></i> No la sabia
                        </div>
                        <p class="mb-0">
                            <strong>Reinicia</strong> la carta: intervalo = 1 dia. Facilidad
                            baja. Volvera manana y pasado.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-4">
                    <div class="p-2 border-start border-2 border-warning bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-meh"></i> Casi
                        </div>
                        <p class="mb-0">
                            <strong>Intervalo corto</strong>: 2-3 dias. Facilidad sin cambio.
                            Apropiado cuando "la tienes en la punta de la lengua".
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-4">
                    <div class="p-2 border-start border-2 border-success bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-check"></i> La sabia
                        </div>
                        <p class="mb-0">
                            <strong>Intervalo largo</strong>: se multiplica por la facilidad.
                            Facilidad sube. La carta desaparece dias o semanas.
                        </p>
                    </div>
                </div>
            </div>

            <!-- 6. Los 4 intervalos SM-2 -->
            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Como evoluciona una carta en SM-2 (4 intervalos):</strong>
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.8rem;">
                <div class="col-6 col-md-3">
                    <div class="p-2 bg-white rounded border text-center">
                        <div style="font-size: 1.3rem; font-weight: 600; color: #212529;">1d</div>
                        <div class="text-muted">Nueva</div>
                    </div>
                </div>
                <div class="col-6 col-md-3">
                    <div class="p-2 bg-white rounded border text-center">
                        <div style="font-size: 1.3rem; font-weight: 600; color: #212529;">6d</div>
                        <div class="text-muted">En repaso</div>
                    </div>
                </div>
                <div class="col-6 col-md-3">
                    <div class="p-2 bg-white rounded border text-center">
                        <div style="font-size: 1.3rem; font-weight: 600; color: #212529;">15d</div>
                        <div class="text-muted">Madurando</div>
                    </div>
                </div>
                <div class="col-6 col-md-3">
                    <div class="p-2 bg-white rounded border text-center">
                        <div style="font-size: 1.3rem; font-weight: 600; color: #198754;">21d+</div>
                        <div class="text-muted">Dominada</div>
                    </div>
                </div>
            </div>

            <div class="alert alert-success mb-3" style="font-size: 0.82rem;">
                <strong><i class="fas fa-trophy text-warning"></i> Meta:</strong>
                <p class="mb-0 mt-1">
                    Que cada tecnica llegue al intervalo <strong>21d+</strong> y aparezca con estado
                    <strong>"dominada"</strong>. Entonces cuenta para los <strong>logros MCER</strong>
                    (primera tecnica, 50 tecnicas, B1, B2, C1, C2) y suma al <strong>ranking</strong>.
                </p>
            </div>

            <!-- 7. Por que el catalogo no basta -->
            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Por que el catalogo no es suficiente:</strong>
            </p>

            <ul class="small mb-3 ps-3" style="font-size: 0.82rem;">
                <li><strong>No actualiza el SRS.</strong> Ver una carta en el catalogo no registra tu calificacion, no mueve intervalos.</li>
                <li><strong>No prioriza.</strong> En el catalogo ves todas por igual; en la sesion ves <em>solo las vencidas</em>, en orden de urgencia.</li>
                <li><strong>No hay feedback.</strong> El algoritmo solo aprende cuando le dices "sabia / casi / no".</li>
                <li><strong>No cuenta para logros.</strong> Las tecnicas dominadas cuentan; las vistas en catalogo, no.</li>
            </ul>

            <!-- 8. Errores comunes -->
            <div class="alert alert-warning mb-3" style="font-size: 0.82rem;">
                <strong><i class="fas fa-exclamation-triangle"></i> Errores comunes al empezar:</strong>
                <ul class="mb-0 mt-1 ps-3">
                    <li><strong>Pulsar "Practica esta tecnica" pensando que es un flashcard.</strong> Es un enlace al texto, no una carta de repaso.</li>
                    <li><strong>Calificar siempre "La sabia"</strong> para quitartelas de encima. Los intervalos se alargan de mas y las olvidas.</li>
                    <li><strong>Hacer sesiones maratonicas.</strong> 50 cartas de golpe &gt; 20-30 min/dia. Constancia &gt; cantidad.</li>
                    <li><strong>Ignorar el SRS durante dias.</strong> El backlog crece; al volver, veras 100+ vencidas y te agobiara.</li>
                    <li><strong>Cambiar el filtro a cada rato.</strong> Elige un nivel y un proceso y mantenlos durante la sesion.</li>
                </ul>
            </div>

            <hr style="margin: 1rem 0;">

            <p class="text-secondary mb-3" style="font-size: 0.82rem;">
                <i class="fas fa-lightbulb text-warning me-1"></i>
                <em>Regla de oro: <strong>10-15 minutos al dia</strong> en sesion. Al principio veras cartas nuevas;
                en unas semanas empezaras a ver las mismas tecnicas reaparecer a intervalos cada vez mayores.
                Eso significa que estas aprendiendo: el SRS te muestra cada vez menos lo que ya dominas.</em>
            </p>

            <div class="d-flex gap-2 flex-wrap">
{botones_html}
            </div>
        </div>
    </div>
"""

# ── 8. Insertar ─────────────────────────────────────────
marker = f"{{% block {bloque} %}}"
pos = content.find(marker)
pos_fin = pos + len(marker)
content = content[:pos_fin] + tarjeta + content[pos_fin:]

TPL.write_text(content, encoding="utf-8")
print(f"\n[6] [OK] Tarjeta detallada insertada")
print(f"    Nuevo tamano: {len(content)} bytes")

# ── 9. manage.py check ──────────────────────────────────
print(f"\n[7] Verificando manage.py check:")
r = subprocess.run([sys.executable, "manage.py", "check"], capture_output=True, text=True)
if r.returncode != 0:
    print(f"    [FAIL] {r.stdout}")
    sys.exit(1)
print("    [OK] pasa")

# ── 10. Test client ─────────────────────────────────────
print(f"\n[8] Test client /lectura/flashcards/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_flash_det", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_flash_det", password="Test1234!")
r = c.get("/lectura/flashcards/")
print(f"    /lectura/flashcards/ -> {r.status_code}")

if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    checks = {
        "tarjeta-flashcards-detallada": ID_NUEVA in html,
        "tarjeta vieja eliminada": ID_VIEJA not in html,
        "catalogo vs sesion": "Catalogo (esta pantalla)" in html or "catalogo" in html.lower(),
        "los 3 botones": all(x in html for x in ["No la sabia", "Casi", "La sabia"]),
        "los 4 intervalos": all(x in html for x in ["1d", "6d", "15d", "21d"]),
        "errores comunes": "Errores comunes" in html,
        "por que no basta": "Por que el catalogo no es suficiente" in html or "no es suficiente" in html,
        "cta sesion": "Iniciar sesión de repaso" in html or "Iniciar sesion" in html,
    }
    for check, resultado in checks.items():
        print(f"    [{'OK' if resultado else 'FAIL'}] {check}")

u.delete()

print()
print("=" * 78)
print("*** TARJETA DETALLADA INSTALADA ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/lectura/flashcards/")