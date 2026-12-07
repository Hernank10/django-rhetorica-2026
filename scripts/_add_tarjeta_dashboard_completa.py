"""
Reemplaza la tarjeta generica de /estudiante/ (dashboard principal) por
una tarjeta completa de orientacion: progreso, metricas, ruta y acciones.

Idempotente: si ya existe 'tarjeta-dashboard-bienvenida', no hace nada.
"""
import os
import re
import sys
import subprocess
from pathlib import Path

TPL = Path("core/templates/core/estudiante/dashboard.html")
ID_NUEVA = "tarjeta-dashboard-bienvenida"
ID_VIEJA = "tarjeta-guia-certificados"

print("=" * 78)
print("TARJETA COMPLETA EN /estudiante/ (dashboard)")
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
    ("estudiante:cursos",          "Mis cursos",          "fa-graduation-cap"),
    ("estudiante:evaluaciones",    "Evaluaciones",        "fa-clipboard-check"),
    ("estudiante:logros",          "Logros",              "fa-medal"),
    ("estudiante:mis_certificados","Certificados",        "fa-certificate"),
    ("estudiante:estadisticas",    "Estadisticas",        "fa-chart-line"),
    ("estudiante:ranking",         "Ranking",             "fa-trophy"),
    ("lectura:indice",             "Lectura MCER",        "fa-book-open"),
    ("lectura:flashcards_sesion",  "Repasar flashcards",  "fa-layer-group"),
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
botones_preferidos = ["Mis cursos", "Evaluaciones", "Logros", "Certificados", "Estadisticas"]
botones = [b for b in botones_preferidos if b in urls_ok]

botones_html = "\n".join([
    f'''                    <a href="{{% url '{urls_ok[b][0]}' %}}" class="btn btn-sm btn-dark">
                        <i class="fas {urls_ok[b][1]}"></i> {b}
                    </a>'''
    for b in botones
])

# ── 7. Construir tarjeta completa ────────────────────────
# Usar <!-- --> en lugar de {# #} dentro de f-string
tarjeta = f"""

    <div class="card mb-4 shadow-sm" id="{ID_NUEVA}"
         style="border: 1px solid #dee2e6; border-top: 4px solid #0d6efd;">
        <div class="card-body">

            <!-- Cabecera: bienvenida + nivel global -->
            <div class="d-flex justify-content-between align-items-start mb-3 flex-wrap gap-2">
                <div>
                    <p class="text-uppercase mb-1" style="font-size: 0.7rem; letter-spacing: 0.1em; color: #6c757d;">
                        Panel de inicio
                    </p>
                    <h5 class="mb-0" style="color: #212529;">
                        <i class="fas fa-hand-sparkles text-primary"></i> Bienvenido/a a tu panel
                    </h5>
                </div>
                <span class="badge bg-primary rounded-0" style="font-size: 0.7rem;">
                    Recorrido MCER: A1 &rarr; C2
                </span>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.9rem; line-height: 1.6;">
                Esta es tu <strong>central de progreso</strong>. Aqui ves tu avance global,
                tus cursos activos, los logros desbloqueados, los certificados obtenidos
                y las tareas pendientes. Abajo tienes el detalle de cada seccion.
            </p>

            <!-- Bloque: el camino del aprendizaje -->
            <div class="p-3 mb-3 rounded" style="background-color: #f8f9fa; border-left: 3px solid #0d6efd;">
                <div class="text-uppercase mb-2" style="font-size: 0.7rem; color: #6c757d; letter-spacing: 0.05em;">
                    <i class="fas fa-route"></i> El camino del aprendizaje
                </div>
                <div class="row g-2 text-center" style="font-size: 0.8rem;">
                    <div class="col-4 col-md-2">
                        <div class="p-2 bg-white rounded border">
                            <i class="fas fa-book-open text-primary"></i>
                            <div class="mt-1">Leccion</div>
                        </div>
                    </div>
                    <div class="col-4 col-md-2">
                        <div class="p-2 bg-white rounded border">
                            <i class="fas fa-layer-group text-info"></i>
                            <div class="mt-1">Modulo</div>
                        </div>
                    </div>
                    <div class="col-4 col-md-2">
                        <div class="p-2 bg-white rounded border">
                            <i class="fas fa-graduation-cap text-success"></i>
                            <div class="mt-1">Curso</div>
                        </div>
                    </div>
                    <div class="col-4 col-md-2">
                        <div class="p-2 bg-white rounded border">
                            <i class="fas fa-clipboard-check text-warning"></i>
                            <div class="mt-1">Evaluacion</div>
                        </div>
                    </div>
                    <div class="col-4 col-md-2">
                        <div class="p-2 bg-white rounded border">
                            <i class="fas fa-certificate text-danger"></i>
                            <div class="mt-1">Certificado</div>
                        </div>
                    </div>
                    <div class="col-4 col-md-2">
                        <div class="p-2 bg-white rounded border">
                            <i class="fas fa-medal text-warning"></i>
                            <div class="mt-1">Logro</div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Bloque: como leer las metricas -->
            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Como leer tus metricas:</strong>
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.82rem;">
                <div class="col-12 col-md-4">
                    <div class="p-2 border-start border-2 border-primary bg-light">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-graduation-cap"></i> Cursos activos
                        </div>
                        <p class="mb-0">
                            Cursos en los que estas inscrito. Cada uno tiene modulos, lecciones y evaluacion final.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-4">
                    <div class="p-2 border-start border-2 border-success bg-light">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-check-circle"></i> Lecciones completadas
                        </div>
                        <p class="mb-0">
                            Lecciones que has terminado. Suma a tu progreso MCER y al ranking.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-4">
                    <div class="p-2 border-start border-2 border-warning bg-light">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-medal"></i> Logros
                        </div>
                        <p class="mb-0">
                            Hitos desbloqueados (primera tecnica, aprendiz, B1, B2, C1, C2). Cada uno suma puntos.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-4">
                    <div class="p-2 border-start border-2 border-danger bg-light">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-certificate"></i> Certificados
                        </div>
                        <p class="mb-0">
                            Certificados obtenidos al aprobar evaluaciones finales. Descargables en PDF.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-4">
                    <div class="p-2 border-start border-2 border-dark bg-light">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-percentage"></i> Tasa de aciertos
                        </div>
                        <p class="mb-0">
                            Porcentaje de ejercicios correctos. Sube con practica; no es una nota, es una guia.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-4">
                    <div class="p-2 border-start border-2 border-info bg-light">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-layer-group"></i> Recorrido MCER
                        </div>
                        <p class="mb-0">
                            Tecnicas dominadas por nivel (A1 a C2). Es la metrica global de tu avance.
                        </p>
                    </div>
                </div>
            </div>

            <!-- Bloque: por donde empezar -->
            <div class="alert alert-primary mb-3" style="font-size: 0.85rem;">
                <strong><i class="fas fa-rocket"></i> Si estas empezando, este es el orden recomendado:</strong>
                <ol class="mb-0 mt-2 ps-3">
                    <li class="mb-1">
                        <strong>Inscribete en un curso basico.</strong>
                        Empieza por <em>Comprension Lectora</em>, <em>Morfologia</em>, <em>Ortografia</em>
                        o <em>Sintaxis</em>. Son la base de todo lo demas.
                    </li>
                    <li class="mb-1">
                        <strong>Haz la primera leccion.</strong>
                        Son cortas (10-15 min). Al completarla, tu contador de <em>lecciones completadas</em> sube.
                    </li>
                    <li class="mb-1">
                        <strong>Cuando termines un modulo, haz la evaluacion.</strong>
                        Veras las <em>evaluaciones disponibles</em> aparecer aqui. Aprobarlas desbloquea el certificado.
                    </li>
                    <li class="mb-1">
                        <strong>Repasa con flashcards SRS.</strong>
                        Las tecnicas que aprendas se refuerzan con repaso espaciado (SM-2). 10 min/dia basta.
                    </li>
                    <li class="mb-0">
                        <strong>Revisa tus logros.</strong>
                        Cada hito (primera tecnica, 50 tecnicas, B1, B2...) desbloquea puntos y te sube en el ranking.
                    </li>
                </ol>
            </div>

            <!-- Bloque: estado actual (compacto) -->
            <div class="d-flex align-items-center gap-2 flex-wrap mb-3">
                <span class="badge bg-light text-dark border" style="font-size: 0.78rem;">
                    <i class="fas fa-graduation-cap"></i> Cursos: <strong>0</strong>
                </span>
                <span class="badge bg-light text-dark border" style="font-size: 0.78rem;">
                    <i class="fas fa-check-circle"></i> Lecciones: <strong>0</strong>
                </span>
                <span class="badge bg-light text-dark border" style="font-size: 0.78rem;">
                    <i class="fas fa-medal"></i> Logros: <strong>0</strong>
                </span>
                <span class="badge bg-light text-dark border" style="font-size: 0.78rem;">
                    <i class="fas fa-certificate"></i> Certificados: <strong>1</strong>
                </span>
                <span class="badge bg-light text-dark border" style="font-size: 0.78rem;">
                    <i class="fas fa-layer-group"></i> Tecnicas MCER: <strong>0/610</strong>
                </span>
            </div>

            <!-- Nota sobre el certificado ya obtenido -->
            <p class="text-secondary mb-3" style="font-size: 0.82rem;">
                <i class="fas fa-info-circle text-success me-1"></i>
                <em>Ya tienes <strong>1 certificado</strong> (Lectura + Flashcards, 05/11/2026).
                Revisalo en <strong>Certificados</strong>. Para conseguir mas, completa cursos y aprueba sus evaluaciones.</em>
            </p>

            <!-- CTA principal -->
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
print(f"\n[6] [OK] Tarjeta completa insertada")
print(f"    Nuevo tamano: {len(content)} bytes")

# ── 9. manage.py check ──────────────────────────────────
print(f"\n[7] Verificando manage.py check:")
r = subprocess.run([sys.executable, "manage.py", "check"], capture_output=True, text=True)
if r.returncode != 0:
    print(f"    [FAIL] {r.stdout}")
    sys.exit(1)
print("    [OK] pasa")

# ── 10. Test client ─────────────────────────────────────
print(f"\n[8] Test client /estudiante/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_dash_v3", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_dash_v3", password="Test1234!")
r = c.get("/estudiante/")
print(f"    /estudiante/ -> {r.status_code}")

if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    checks = {
        "tarjeta-dashboard-bienvenida": ID_NUEVA in html,
        "tarjeta vieja eliminada": "tarjeta-guia-certificados" not in html,
        "camino del aprendizaje": "camino del aprendizaje" in html.lower(),
        "como leer metricas": "Como leer tus metricas" in html,
        "por donde empezar": "orden recomendado" in html.lower(),
        "certificado mencionado": "Lectura + Flashcards" in html,
        "botones": "Mis cursos" in html and "Evaluaciones" in html,
    }
    for check, resultado in checks.items():
        print(f"    [{'OK' if resultado else 'FAIL'}] {check}")

u.delete()

print()
print("=" * 78)
print("*** TARJETA COMPLETA INSTALADA ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/estudiante/")