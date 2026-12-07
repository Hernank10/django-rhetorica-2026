"""
Tarjeta contextual para /estudiante/ranking/.
ESTRATEGICA: no repite la seccion 'Como leer estas graficas' que ya
tiene la pagina. En su lugar explica:
  - Que 4 dimensiones componen tu posicion
  - Como subir en el ranking (hoja de ruta)
  - Errores a evitar (maratones, saltarse niveles)
  - CTAs a cursos, flashcards, logros

Idempotente: 'tarjeta-ranking-info'.
"""
import os
import re
import sys
import inspect
import subprocess
from pathlib import Path

print("=" * 78)
print("TARJETA CONTEXTUAL EN /estudiante/ranking/")
print("=" * 78)

# ── 1. Resolve URL ──────────────────────────────────────────
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django
django.setup()

from django.urls import resolve, reverse, NoReverseMatch

try:
    match = resolve("/estudiante/ranking/")
    print(f"\n[1] URL /estudiante/ranking/")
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
ID_NUEVA = "tarjeta-ranking-info"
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
    ("estudiante:cursos",           "Mis cursos",          "fa-graduation-cap"),
    ("estudiante:evaluaciones",     "Evaluaciones",        "fa-clipboard-check"),
    ("estudiante:logros",           "Mis logros",          "fa-medal"),
    ("estudiante:estadisticas",     "Mis estadisticas",    "fa-chart-line"),
    ("lectura:flashcards_sesion",   "Repasar flashcards",  "fa-layer-group"),
    ("lectura:indice",              "Textos de lectura",   "fa-book-open"),
]

for name, label, icon in candidatos:
    try:
        url = reverse(name)
        print(f"    [OK]   {name:<32} -> {url}")
        urls_ok[label] = (name, icon)
    except NoReverseMatch:
        print(f"    [FAIL] {name:<32}")

if len(urls_ok) < 3:
    print(f"\n[5] [FAIL] Muy pocas URLs resuelven: {list(urls_ok.keys())}")
    sys.exit(1)

# ── 6. Detectar bloque ────────────────────────────────────
bloque = None
for b in ["content", "panel", "main", "contenido"]:
    if f"{{% block {b} %}}" in content:
        bloque = b
        break

if not bloque:
    print(f"\n[6] [FAIL] No se encontro bloque")
    for m in re.finditer(r"{%\s*block\s+(\w+)", content):
        print(f"      - {m.group(1)}")
    sys.exit(1)

print(f"\n[6] Bloque: '{bloque}'")

# ── 7. Botones ────────────────────────────────────────────
botones_preferidos = ["Mis cursos", "Repasar flashcards", "Mis logros"]
botones = [b for b in botones_preferidos if b in urls_ok]

botones_html = "\n".join([
    f'''                    <a href="{{% url '{urls_ok[b][0]}' %}}" class="btn btn-sm btn-dark">
                        <i class="fas {urls_ok[b][1]}"></i> {b}
                    </a>'''
    for b in botones
])

# ── 8. Tarjeta ESTRATEGICA ────────────────────────────────
# OJO: <!-- --> en vez de {# #} dentro de f-string
tarjeta = f"""

    <div class="card mb-4 shadow-sm" id="{ID_NUEVA}"
         style="border: 1px solid #dee2e6; border-left: 4px solid #0d6efd;">
        <div class="card-body">
            <div class="d-flex justify-content-between align-items-start mb-3">
                <div>
                    <p class="text-uppercase mb-1" style="font-size: 0.7rem; letter-spacing: 0.1em; color: #6c757d;">
                        Estrategia de mejora
                    </p>
                    <h5 class="mb-0" style="color: #212529;">
                        <i class="fas fa-ranking-star text-primary"></i> Como subir en el ranking
                    </h5>
                </div>
                <span class="badge bg-primary rounded-0" style="font-size: 0.7rem;">
                    Hoja de ruta
                </span>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.9rem; line-height: 1.6;">
                Tu posicion depende de <strong>cuatro dimensiones</strong>. No hace falta ser el mejor en todas:
                con subir una o dos de forma sostenida, escalas decenas de puestos. Aqui tienes el mapa
                completo y el orden recomendado para empezar.
            </p>

            <!-- Las 4 dimensiones -->
            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Que 4 dimensiones determinan tu posicion:</strong>
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.82rem;">
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-primary bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-check-circle"></i> Lecciones completadas
                        </div>
                        <p class="mb-0">
                            <strong>La metrica de mas peso</strong> en el ranking actual.
                            Cada leccion de curso que terminas suma 1.
                            Si estas en 0, esta es tu prioridad #1.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-success bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-percentage"></i> Tasa de acierto
                        </div>
                        <p class="mb-0">
                            <strong>Precision en ejercicios.</strong> Sube respondiendo bien
                            los ejercicios (textos, evaluaciones, biblioteca). No sirve de nada
                            hacer muchos si fallas la mayoria.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-warning bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-bullseye"></i> Respuestas correctas
                        </div>
                        <p class="mb-0">
                            <strong>Volumen de aciertos</strong> (no porcentaje, numero absoluto).
                            A mas respuestas correctas, mas arriba en el ranking. Combina
                            con la tasa: quieres ambas altas.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-info bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-layer-group"></i> Tecnicas MCER dominadas
                        </div>
                        <p class="mb-0">
                            <strong>Tecnicas con estado "dominada" en tu SRS.</strong>
                            Sube repasando con flashcards hasta que la tecnica supere los
                            21 dias de intervalo.
                        </p>
                    </div>
                </div>
            </div>

            <!-- Hoja de ruta -->
            <div class="p-3 mb-3 rounded" style="background-color: #f0f7ff; border-left: 3px solid #0d6efd;">
                <div class="text-uppercase mb-2" style="font-size: 0.7rem; color: #6c757d; letter-spacing: 0.05em;">
                    <i class="fas fa-route"></i> Hoja de ruta para subir (orden recomendado)
                </div>
                <ol class="mb-0 ps-3" style="font-size: 0.85rem;">
                    <li class="mb-2">
                        <strong>Inscribete en 1 curso basico.</strong>
                        Comprension Lectora, Morfologia, Ortografia o Sintaxis.
                        <em>Objetivo: pasar de 0 a 1 curso activo.</em>
                    </li>
                    <li class="mb-2">
                        <strong>Completa las primeras 3 lecciones.</strong>
                        Son cortas (10-15 min c/u). <em>Objetivo: subir de 0 a 3 lecciones completadas.</em>
                    </li>
                    <li class="mb-2">
                        <strong>Haz la evaluacion del primer modulo.</strong>
                        Aprobarla suma a "respuestas correctas" y mejora tu tasa de acierto.
                        <em>Objetivo: tasa &gt; 0%.</em>
                    </li>
                    <li class="mb-2">
                        <strong>Repasa 10 flashcards al dia.</strong>
                        Dominar tecnicas MCER sube la 4a dimension. <em>Objetivo: 5-10 tecnicas dominadas.</em>
                    </li>
                    <li class="mb-0">
                        <strong>Sube de cuartil.</strong>
                        Con lo anterior pasas del ultimo 25% al siguiente cuartil.
                        <em>Objetivo: percentil &gt; 25%.</em>
                    </li>
                </ol>
            </div>

            <!-- Prioridad actual -->
            <div class="alert alert-warning mb-3" style="font-size: 0.82rem;">
                <strong><i class="fas fa-exclamation-triangle"></i> Tu prioridad ahora mismo:</strong>
                <p class="mb-0 mt-1">
                    Estas en el <strong>ultimo cuartil</strong> y tu tasa de acierto es <strong>0%</strong>
                    (aun no has respondido ejercicios). <strong>No te preocupes:</strong> es el punto
                    de partida normal. Empieza por <strong>un curso y tres lecciones</strong>.
                    En 2-3 dias veras como tu posicion sube decenas de puestos
                    (la mayoria de companeros tambien esta empezando).
                </p>
            </div>

            <!-- Errores a evitar -->
            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Errores que te mantendrian en el fondo:</strong>
            </p>

            <ul class="small mb-3 ps-3" style="font-size: 0.82rem;">
                <li><strong>Saltar a cursos avanzados.</strong> Los niveles superiores asumen fundamentos; si fallas, tu tasa de acierto se hunde.</li>
                <li><strong>Hacer maratones un dia y desaparecer.</strong> El ranking premia constancia: 20 min/dia &gt; 3h los sabados.</li>
                <li><strong>Ignorar los errores.</strong> Si un ejercicio te falla, vuelve a la tecnica antes de seguir.</li>
                <li><strong>No usar flashcards.</strong> La 4a dimension (tecnicas MCER dominadas) solo sube con repaso espaciado.</li>
                <li><strong>Competir con el Top 10 desde el dia 1.</strong> Comparate con el promedio de la clase, no con los primeros.</li>
            </ul>

            <hr style="margin: 1rem 0;">

            <p class="text-secondary mb-3" style="font-size: 0.82rem;">
                <i class="fas fa-lightbulb text-warning me-1"></i>
                <em>El ranking <strong>no es una nota</strong>: es una foto de tu progreso frente al grupo.
                Su valor esta en <strong>motivar</strong>, no en juzgar. Si subes de cuartil, vas bien.
                Si llegas al Top 10, excelente. Si no, sigues aprendiendo igual.</em>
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
print(f"\n[9] Test client /estudiante/ranking/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_ranking_v2", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_ranking_v2", password="Test1234!")
r = c.get("/estudiante/ranking/")
print(f"    /estudiante/ranking/ -> {r.status_code}")

if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    checks = {
        "tarjeta-ranking-info": ID_NUEVA in html,
        "explica 4 dimensiones": "4 dimensiones" in html or "cuatro dimensiones" in html,
        "hoja de ruta": "Hoja de ruta" in html,
        "errores a evitar": "Errores que te mantendrian" in html,
        "no repite graficas": "Como leer estas graficas" not in html.replace("Cómo leer estas gráficas", ""),
        "cta cursos": "Mis cursos" in html,
        "cta flashcards": "Repasar flashcards" in html,
    }
    for check, resultado in checks.items():
        print(f"    [{'OK' if resultado else 'FAIL'}] {check}")

u.delete()

print()
print("=" * 78)
print("*** TARJETA INSTALADA ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/estudiante/ranking/")