"""
Reemplaza la tarjeta generica de /estudiante/logros/ por una tarjeta
ampliada que explica LOGROS + RANKING + niveles MCER + puntos.

Idempotente: si ya existe 'tarjeta-logros-ranking', no hace nada.
"""
import os
import re
import sys
import subprocess
from pathlib import Path

TPL = Path("core/templates/core/estudiante/mis_logros.html")
ID_NUEVA = "tarjeta-logros-ranking"
ID_VIEJA = "tarjeta-guia-certificados"

print("=" * 78)
print("TARJETA AMPLIADA EN /estudiante/logros/")
print("=" * 78)

if not TPL.exists():
    print(f"[FAIL] No existe {TPL}")
    sys.exit(1)

content = TPL.read_text(encoding="utf-8")
print(f"\n[1] Template: {TPL}")
print(f"    Tamano: {len(content)} bytes")

# ── 2. Idempotencia ─────────────────────────────────────────
if ID_NUEVA in content:
    print(f"\n[2] [SKIP] La tarjeta '{ID_NUEVA}' ya existe")
    sys.exit(0)

# ── 3. Remover la tarjeta generica anterior (si existe) ─────
if ID_VIEJA in content:
    print(f"\n[3] [INFO] Removiendo tarjeta generica anterior '{ID_VIEJA}'...")
    # Encontrar el div completo con id ID_VIEJA
    patron = re.compile(
        r'<div[^>]*id="' + re.escape(ID_VIEJA) + r'"[^>]*>.*?</div>\s*(?=<div|{%|$)',
        re.DOTALL,
    )
    # Es dificil con regex el balance de divs. Estrategia alternativa:
    # buscar desde id hasta el cierre de la tarjeta contando <div> y </div>
    idx = content.find(f'id="{ID_VIEJA}"')
    if idx == -1:
        print("    [WARN] No se encontro el id (puede estar ya reemplazado)")
    else:
        # Retroceder al <div que abre
        inicio = content.rfind("<div", 0, idx)
        if inicio == -1:
            inicio = idx
        # Contar divs desde inicio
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
            content = content[:inicio] + content[cierre:]
            print(f"    [OK] Tarjeta eliminada ({cierre - inicio} bytes)")
        else:
            print("    [WARN] No se pudo cerrar el div correctamente")
else:
    print(f"\n[3] [INFO] No habia tarjeta generica anterior")

# ── 4. Verificar URLs ──────────────────────────────────────
print(f"\n[4] Verificando URLs disponibles:")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django
django.setup()

from django.urls import reverse, NoReverseMatch

urls_ok = {}
candidatos = [
    ("estudiante:ranking",           "Ver ranking",         "fa-trophy"),
    ("estudiante:estadisticas",      "Mis estadisticas",    "fa-chart-line"),
    ("lectura:flashcards_sesion",    "Repasar flashcards",  "fa-layer-group"),
    ("lectura:flashcards_lectura",   "Catalogo flashcards", "fa-th"),
    ("lectura:indice",               "Textos de lectura",   "fa-book-open"),
    ("biblioteca",                   "Biblioteca ejercicios","fa-dumbbell"),
]

for name, label, icon in candidatos:
    try:
        url = reverse(name)
        print(f"    [OK]   {name:<30} -> {url}")
        urls_ok[label] = (name, icon)
    except NoReverseMatch:
        print(f"    [FAIL] {name:<30}")

# ── 5. Botones ─────────────────────────────────────────────
botones_preferidos = ["Ver ranking", "Mis estadisticas", "Repasar flashcards"]
botones = [b for b in botones_preferidos if b in urls_ok]

if len(botones) < 2:
    print(f"\n[5] [FAIL] Muy pocos botones resuelven: {botones}")
    sys.exit(1)

botones_html = "\n".join([
    f'''                    <a href="{{% url '{urls_ok[b][0]}' %}}" class="btn btn-sm btn-dark">
                        <i class="fas {urls_ok[b][1]}"></i> {b}
                    </a>'''
    for b in botones
])

# ── 6. Detectar bloque ────────────────────────────────────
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

# ── 7. Construir tarjeta ampliada ─────────────────────────
tarjeta = f"""

    <div class="card mb-4 shadow-sm" id="{ID_NUEVA}"
         style="border: 1px solid #dee2e6; border-left: 4px solid #ffc107;">
        <div class="card-body">
            <div class="d-flex justify-content-between align-items-start mb-3">
                <div>
                    <p class="text-uppercase mb-1" style="font-size: 0.7rem; letter-spacing: 0.1em; color: #6c757d;">
                        Sistema de recompensas
                    </p>
                    <h5 class="mb-0" style="color: #212529;">
                        <i class="fas fa-trophy text-warning"></i> Logros y ranking
                    </h5>
                </div>
                <span class="badge bg-warning text-dark rounded-0" style="font-size: 0.7rem;">
                    6 logros · hasta 900 pts
                </span>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.9rem; line-height: 1.6;">
                Los <strong>logros</strong> reconocen hitos de tu progreso con el MCER.
                Cada logro suma <strong>puntos</strong>, y los puntos determinan tu
                posicion en el <strong>ranking</strong> global. Cuantos mas logros desbloquees,
                mas arriba estaras.
            </p>

            <!-- Dos columnas: logros vs ranking -->
            <div class="row g-2 mb-3" style="font-size: 0.85rem;">
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-warning bg-light">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-medal"></i> Logros
                        </div>
                        <ul class="mb-0 ps-3" style="font-size: 0.82rem;">
                            <li>Hitos por nivel MCER (A1 → C2)</li>
                            <li>Se desbloquean al dominar tecnicas</li>
                            <li>Cada uno otorga puntos (10 → 900)</li>
                            <li>Se guardan permanentemente</li>
                        </ul>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-dark bg-light">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-ranking-star"></i> Ranking
                        </div>
                        <ul class="mb-0 ps-3" style="font-size: 0.82rem;">
                            <li>Posicion global entre estudiantes</li>
                            <li>Ordenado por puntos totales</li>
                            <li>Se actualiza al ganar puntos</li>
                            <li>Compara tu progreso con otros</li>
                        </ul>
                    </div>
                </div>
            </div>

            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Tabla de logros por nivel:</strong>
            </p>

            <table class="table table-sm table-borderless mb-3" style="font-size: 0.82rem;">
                <thead>
                    <tr style="border-bottom: 2px solid #dee2e6;">
                        <th style="font-weight: 500; color: #6c757d;">Logro</th>
                        <th style="font-weight: 500; color: #6c757d;">Requisito</th>
                        <th class="text-end" style="font-weight: 500; color: #6c757d;">Puntos</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><span style="color: #198754;">🌱</span> Primera tecnica</td>
                        <td>Domina 1 tecnica MCER</td>
                        <td class="text-end"><span class="badge bg-secondary rounded-0">10</span></td>
                    </tr>
                    <tr>
                        <td><span style="color: #0d6efd;">📖</span> Aprendiz MCER</td>
                        <td>Domina 50 tecnicas</td>
                        <td class="text-end"><span class="badge bg-secondary rounded-0">20</span></td>
                    </tr>
                    <tr>
                        <td><span style="color: #ffc107;">🎯</span> B1 alcanzado</td>
                        <td>310 tecnicas hasta B1</td>
                        <td class="text-end"><span class="badge bg-warning text-dark rounded-0">30</span></td>
                    </tr>
                    <tr>
                        <td><span style="color: #fd7e14;">🚀</span> B2 alcanzado</td>
                        <td>410 tecnicas hasta B2</td>
                        <td class="text-end"><span class="badge bg-warning text-dark rounded-0">40</span></td>
                    </tr>
                    <tr>
                        <td><span style="color: #dc3545;">🏅</span> C1 alcanzado</td>
                        <td>510 tecnicas hasta C1</td>
                        <td class="text-end"><span class="badge bg-danger rounded-0">500</span></td>
                    </tr>
                    <tr>
                        <td><span style="color: #6f42c1;">👑</span> C2 alcanzado</td>
                        <td>600 tecnicas hasta C2</td>
                        <td class="text-end"><span class="badge bg-dark rounded-0">900</span></td>
                    </tr>
                </tbody>
            </table>

            <div class="alert alert-light border mb-3" style="font-size: 0.82rem;">
                <strong><i class="fas fa-bolt text-warning"></i> Como ganar puntos mas rapido:</strong>
                <ul class="mb-0 ps-3 mt-1">
                    <li><strong>Domina tecnicas</strong> repasandolas con flashcards (SM-2). Cada tecnica dominada cuenta para los logros.</li>
                    <li><strong>Completa textos</strong> de lectura: cada texto suma a tu progreso MCER.</li>
                    <li><strong>Aprueba evaluaciones</strong> de los cursos: refuerzan las tecnicas aprendidas.</li>
                    <li><strong>Constancia diaria</strong> &gt; sesiones maratonianas. 10-15 min al dia bastan.</li>
                </ul>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.82rem;">
                <i class="fas fa-info-circle me-1"></i>
                <em>El ranking se actualiza en tiempo real. No necesitas hacer nada especial:
                cada accion que suma puntos te sube automaticamente en la clasificacion.</em>
            </p>

            <div class="d-flex gap-2 flex-wrap">
{botones_html}
            </div>
        </div>
    </div>
"""

# ── 8. Insertar al inicio del bloque ─────────────────────
marker = f"{{% block {bloque} %}}"
pos = content.find(marker)
pos_fin = pos + len(marker)
content = content[:pos_fin] + tarjeta + content[pos_fin:]

TPL.write_text(content, encoding="utf-8")
print(f"\n[6] [OK] Tarjeta insertada")
print(f"    Nuevo tamano: {len(content)} bytes")

# ── 9. Verificar manage.py check ────────────────────────
print(f"\n[7] Verificando manage.py check:")
r = subprocess.run([sys.executable, "manage.py", "check"], capture_output=True, text=True)
if r.returncode != 0:
    print(f"    [FAIL] {r.stdout}")
    sys.exit(1)
print("    [OK] pasa")

# ── 10. Test client ─────────────────────────────────────
print(f"\n[8] Test client /estudiante/logros/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_logros_v2", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_logros_v2", password="Test1234!")
r = c.get("/estudiante/logros/")
print(f"    /estudiante/logros/ -> {r.status_code}")

if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    checks = {
        "tarjeta-logros-ranking": ID_NUEVA in html,
        "tabla niveles": "Tabla de logros por nivel" in html,
        "ranking explicado": "Ranking" in html and "puntos totales" in html,
        "tabla puntos": "310 tecnicas" in html and "600 tecnicas" in html,
    }
    for check, resultado in checks.items():
        print(f"    [{'OK' if resultado else 'FAIL'}] {check}")
elif r.status_code in (301, 302):
    print(f"    [INFO] Redirige a {r.url}")

u.delete()

print()
print("=" * 78)
print("*** TARJETA AMPLIADA INSTALADA ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/estudiante/logros/")