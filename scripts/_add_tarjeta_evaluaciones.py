"""
Reemplaza la tarjeta generica de /estudiante/evaluaciones/ por una tarjeta
contextual especifica del sistema de evaluaciones (intentos, puntajes,
relacion con cursos y logros).

Idempotente: si ya existe 'tarjeta-evaluaciones-info', no hace nada.
"""
import os
import re
import sys
import subprocess
from pathlib import Path

TPL = Path("core/templates/core/estudiante/mis_evaluaciones.html")
ID_NUEVA = "tarjeta-evaluaciones-info"
ID_VIEJA = "tarjeta-guia-certificados"

print("=" * 78)
print("TARJETA CONTEXTUAL EN /estudiante/evaluaciones/")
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
        # Retroceder al <div que abre
        inicio = content.rfind("<div", 0, idx)
        if inicio == -1:
            inicio = idx

        # Contar <div> y </div> (ignorando los que estan dentro de strings JS)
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
            # Verificar que es la tarjeta correcta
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
    ("estudiante:cursos",          "Explorar cursos",     "fa-graduation-cap"),
    ("estudiante:ranking",         "Ver ranking",         "fa-trophy"),
    ("estudiante:estadisticas",    "Mis estadisticas",    "fa-chart-line"),
    ("estudiante:logros",          "Mis logros",          "fa-medal"),
    ("biblioteca",                 "Biblioteca ejercicios","fa-dumbbell"),
]

for name, label, icon in candidatos:
    try:
        url = reverse(name)
        print(f"    [OK]   {name:<30} -> {url}")
        urls_ok[label] = (name, icon)
    except NoReverseMatch:
        print(f"    [FAIL] {name:<30}")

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
botones_preferidos = ["Explorar cursos", "Ver ranking", "Mis estadisticas"]
botones = [b for b in botones_preferidos if b in urls_ok]

botones_html = "\n".join([
    f'''                    <a href="{{% url '{urls_ok[b][0]}' %}}" class="btn btn-sm btn-dark">
                        <i class="fas {urls_ok[b][1]}"></i> {b}
                    </a>'''
    for b in botones
])

# ── 7. Construir tarjeta contextual ───────────────────────
# Nota: usar <!-- --> en vez de {# #} para evitar conflicto con f-string
tarjeta = f"""

    <div class="card mb-4 shadow-sm" id="{ID_NUEVA}"
         style="border: 1px solid #dee2e6; border-left: 4px solid #0d6efd;">
        <div class="card-body">
            <div class="d-flex justify-content-between align-items-start mb-3">
                <div>
                    <p class="text-uppercase mb-1" style="font-size: 0.7rem; letter-spacing: 0.1em; color: #6c757d;">
                        Sistema de evaluaciones
                    </p>
                    <h5 class="mb-0" style="color: #212529;">
                        <i class="fas fa-clipboard-check text-primary"></i> Como funcionan las evaluaciones
                    </h5>
                </div>
                <span class="badge bg-primary rounded-0" style="font-size: 0.7rem;">
                    Auto-evaluacion
                </span>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.9rem; line-height: 1.6;">
                Las <strong>evaluaciones</strong> son pruebas autocorregidas que cierran cada
                modulo de un curso. Puedes intentarlas varias veces: el sistema guarda
                <strong>tu mejor puntaje</strong> y el <strong>ultimo intento</strong>.
                Aprobarlas refuerza las tecnicas y suma puntos para tus logros.
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.85rem;">
                <div class="col-12 col-md-4">
                    <div class="p-2 border-start border-2 border-primary bg-light">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-hourglass-half"></i> Pendientes
                        </div>
                        <p class="mb-0" style="font-size: 0.82rem;">
                            Evaluaciones de cursos en los que estas inscrito y aun no has hecho.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-4">
                    <div class="p-2 border-start border-2 border-success bg-light">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-check-circle"></i> Completadas
                        </div>
                        <p class="mb-0" style="font-size: 0.82rem;">
                            Evaluaciones que ya has intentado al menos una vez.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-4">
                    <div class="p-2 border-start border-2 border-dark bg-light">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-star"></i> Mejor puntaje
                        </div>
                        <p class="mb-0" style="font-size: 0.82rem;">
                            Se guarda el mejor resultado de todos tus intentos. Mejorable.
                        </p>
                    </div>
                </div>
            </div>

            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Como aprovechar las evaluaciones:</strong>
            </p>

            <ol class="small mb-3 ps-3" style="font-size: 0.82rem;">
                <li><strong>Estudia el modulo primero:</strong> lee las lecciones y practica con los ejercicios.</li>
                <li><strong>Haz la evaluacion:</strong> responde sin miedo. Puedes repetirla si no te convence el resultado.</li>
                <li><strong>Revisa los errores:</strong> cada fallo te dice que concepto repasar.</li>
                <li><strong>Vuelve a intentarla:</strong> si mejoras, el "mejor puntaje" se actualiza.</li>
                <li><strong>Aprobarla suma:</strong> al superar el umbral, la evaluacion cuenta para los logros del curso.</li>
            </ol>

            <div class="alert alert-light border mb-3" style="font-size: 0.82rem;">
                <strong><i class="fas fa-lightbulb text-warning"></i> No tienes evaluaciones pendientes?</strong>
                <p class="mb-0 mt-1">
                    Eso significa que no estas inscrito en ningun curso con evaluaciones disponibles,
                    o ya las has completado todas. Puedes explorar el catalogo de cursos para inscribirte,
                    o practicar con la biblioteca de ejercicios.
                </p>
            </div>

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
print(f"\n[8] Test client /estudiante/evaluaciones/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_eval_v2", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_eval_v2", password="Test1234!")
r = c.get("/estudiante/evaluaciones/")
print(f"    /estudiante/evaluaciones/ -> {r.status_code}")

if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    checks = {
        "tarjeta-evaluaciones-info": ID_NUEVA in html,
        "tarjeta vieja eliminada": "tarjeta-guia-certificados" not in html,
        "explica intentos": "intentos" in html.lower(),
        "explica mejor puntaje": "mejor puntaje" in html.lower(),
        "explica cursos": "cursos" in html.lower(),
    }
    for check, resultado in checks.items():
        print(f"    [{'OK' if resultado else 'FAIL'}] {check}")

u.delete()

print()
print("=" * 78)
print("*** TARJETA CONTEXTUAL INSTALADA ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/estudiante/evaluaciones/")