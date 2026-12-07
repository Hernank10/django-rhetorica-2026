"""
Reemplaza la tarjeta generica de /estudiante/cursos/ por una tarjeta
contextual especifica de 'Mis Cursos' (estructura, niveles, como avanzar).

Idempotente: si ya existe 'tarjeta-mis-cursos-info', no hace nada.
"""
import os
import re
import sys
import subprocess
from pathlib import Path

TPL = Path("core/templates/core/estudiante/mis_cursos.html")
ID_NUEVA = "tarjeta-mis-cursos-info"
ID_VIEJA = "tarjeta-guia-certificados"

print("=" * 78)
print("TARJETA CONTEXTUAL EN /estudiante/cursos/")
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

# ── 3. Remover tarjeta vieja (si existe) ────────────────────
print(f"\n[3] Removiendo tarjeta vieja '{ID_VIEJA}' si existe...")
if ID_VIEJA not in content:
    print("    [INFO] No hay tarjeta vieja que remover")
else:
    idx = content.find(f'id="{ID_VIEJA}"')
    if idx == -1:
        print("    [WARN] No se encontro el id en el contenido")
    else:
        inicio = content.rfind("<div", 0, idx)
        if inicio == -1:
            inicio = idx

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
                print(f"    [OK] Tarjeta vieja eliminada ({len(bloque)} bytes)")
            else:
                print(f"    [WARN] El bloque no parece ser la tarjeta vieja. No se elimina.")
                print(f"           Inicio: {bloque[:100]}")
        else:
            print("    [WARN] No se pudo cerrar el div correctamente")

# ── 4. Verificar URLs ──────────────────────────────────────
print(f"\n[4] Verificando URLs disponibles:")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django
django.setup()

from django.urls import reverse, NoReverseMatch

urls_ok = {}
candidatos = [
    ("lista_cursos",                "Catalogo de cursos",  "fa-book"),
    ("estudiante:evaluaciones",     "Evaluaciones",        "fa-clipboard-check"),
    ("estudiante:logros",           "Logros",              "fa-medal"),
    ("estudiante:ranking",          "Ranking",             "fa-trophy"),
    ("estudiante:mis_certificados", "Certificados",        "fa-certificate"),
]

for name, label, icon in candidatos:
    try:
        url = reverse(name)
        print(f"    [OK]   {name:<32} -> {url}")
        urls_ok[label] = (name, icon)
    except NoReverseMatch:
        print(f"    [FAIL] {name:<32}")

if len(urls_ok) < 2:
    print(f"\n[5] [FAIL] Muy pocas URLs resuelven: {list(urls_ok.keys())}")
    sys.exit(1)

# ── 5. Detectar bloque ────────────────────────────────────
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

# ── 6. Construir botones ──────────────────────────────────
botones_preferidos = ["Catalogo de cursos", "Evaluaciones", "Logros"]
botones = [b for b in botones_preferidos if b in urls_ok]

botones_html = "\n".join([
    f'''                    <a href="{{% url '{urls_ok[b][0]}' %}}" class="btn btn-sm btn-dark">
                        <i class="fas {urls_ok[b][1]}"></i> {b}
                    </a>'''
    for b in botones
])

# ── 7. Construir tarjeta contextual ───────────────────────
# IMPORTANTE: no usar {# #} dentro de f-string. Usar <!-- -->
tarjeta = f"""

    <div class="card mb-4 shadow-sm" id="{ID_NUEVA}"
         style="border: 1px solid #dee2e6; border-left: 4px solid #6f42c1;">
        <div class="card-body">
            <div class="d-flex justify-content-between align-items-start mb-3">
                <div>
                    <p class="text-uppercase mb-1" style="font-size: 0.7rem; letter-spacing: 0.1em; color: #6c757d;">
                        Ruta de aprendizaje
                    </p>
                    <h5 class="mb-0" style="color: #212529;">
                        <i class="fas fa-graduation-cap" style="color: #6f42c1;"></i> Como avanzar en tus cursos
                    </h5>
                </div>
                <span class="badge rounded-0" style="font-size: 0.7rem; background-color: #6f42c1;">
                    Cursos activos
                </span>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.9rem; line-height: 1.6;">
                Cada curso esta formado por <strong>3 o 4 modulos</strong>, y cada modulo
                contiene <strong>12 lecciones</strong>. Al completar todas las lecciones,
                desbloqueas la <strong>evaluacion final</strong> del curso y, si la apruebas,
                obtienes su <strong>certificacion</strong>.
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.85rem;">
                <div class="col-12 col-md-4">
                    <div class="p-2 border-start border-2 border-secondary bg-light">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-layer-group"></i> Estructura
                        </div>
                        <p class="mb-0" style="font-size: 0.82rem;">
                            Curso &rarr; Modulos &rarr; Lecciones &rarr; Evaluacion final.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-4">
                    <div class="p-2 border-start border-2 border-secondary bg-light">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-chart-line"></i> Progreso
                        </div>
                        <p class="mb-0" style="font-size: 0.82rem;">
                            El contador <strong>X/12 completadas</strong> te dice cuantas lecciones has terminado.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-4">
                    <div class="p-2 border-start border-2 border-secondary bg-light">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-clock"></i> Duracion
                        </div>
                        <p class="mb-0" style="font-size: 0.82rem;">
                            <strong>120h</strong> (3 modulos) o <strong>180h</strong> (4 modulos).
                            Estimacion, no obligacion.
                        </p>
                    </div>
                </div>
            </div>

            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Niveles disponibles:</strong>
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.82rem;">
                <div class="col-6 col-md-3">
                    <div class="p-2 border-start border-2 border-success">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">Basico</div>
                        <div style="color: #212529;">Fundamentos</div>
                    </div>
                </div>
                <div class="col-6 col-md-3">
                    <div class="p-2 border-start border-2 border-info">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">Principiante</div>
                        <div style="color: #212529;">Introduccion</div>
                    </div>
                </div>
                <div class="col-6 col-md-3">
                    <div class="p-2 border-start border-2 border-warning">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">Intermedio</div>
                        <div style="color: #212529;">Consolidacion</div>
                    </div>
                </div>
                <div class="col-6 col-md-3">
                    <div class="p-2 border-start border-2 border-danger">
                        <div class="text-uppercase" style="font-size: 0.65rem; color: #6c757d;">Avanzado / Experto</div>
                        <div style="color: #212529;">Especializacion</div>
                    </div>
                </div>
            </div>

            <div class="alert alert-light border mb-3" style="font-size: 0.82rem;">
                <strong><i class="fas fa-lightbulb text-warning"></i> Por donde empezar:</strong>
                <p class="mb-0 mt-1">
                    Todos tus cursos estan al <strong>0/12</strong>. Empieza por los cursos
                    de <strong>Basico</strong> (Comprension Lectora, Morfologia, Ortografia, Sintaxis)
                    antes de saltar a Avanzado o Experto. La curva de dificultad es real:
                    los niveles superiores asumen que dominas los fundamentos.
                </p>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.82rem;">
                <i class="fas fa-info-circle me-1"></i>
                <em>Cada leccion completada suma a tu progreso MCER y al ranking global.
                Las evaluaciones finales otorgan los <strong>certificados</strong> que aparecen
                en tu perfil.</em>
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
print(f"\n[6] [OK] Tarjeta insertada")
print(f"    Nuevo tamano: {len(content)} bytes")

# ── 9. manage.py check ──────────────────────────────────
print(f"\n[7] Verificando manage.py check:")
r = subprocess.run([sys.executable, "manage.py", "check"], capture_output=True, text=True)
if r.returncode != 0:
    print(f"    [FAIL] {r.stdout}")
    sys.exit(1)
print("    [OK] pasa")

# ── 10. Test client ─────────────────────────────────────
print(f"\n[8] Test client /estudiante/cursos/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_cursos_v2", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_cursos_v2", password="Test1234!")
r = c.get("/estudiante/cursos/")
print(f"    /estudiante/cursos/ -> {r.status_code}")

if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    checks = {
        "tarjeta-mis-cursos-info": ID_NUEVA in html,
        "tarjeta vieja eliminada": "tarjeta-guia-certificados" not in html,
        "explica estructura": "Modulos" in html and "Lecciones" in html,
        "explica niveles": "Basico" in html and "Experto" in html,
        "explica progreso X/12": "X/12" in html,
    }
    for check, resultado in checks.items():
        print(f"    [{'OK' if resultado else 'FAIL'}] {check}")

u.delete()

print()
print("=" * 78)
print("*** TARJETA CONTEXTUAL INSTALADA ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/estudiante/cursos/")