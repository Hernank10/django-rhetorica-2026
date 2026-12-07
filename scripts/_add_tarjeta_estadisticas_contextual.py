"""
FIX: anade una tarjeta CONTEXTUAL a /estudiante/estadisticas/.
No es la "Guia de certificados" (no encaja aqui), sino una tarjeta
"Que hacer con tus datos" que conecta analisis con accion.

No requiere django.setup(). Idempotente.
"""
import re
import sys
from pathlib import Path

TPL = Path("core/templates/core/estudiante/mis_estadisticas.html")
ID_TARJETA = "tarjeta-acciones-estadisticas"

print("=" * 78)
print("FIX: tarjeta contextual en /estudiante/estadisticas/")
print("=" * 78)

if not TPL.exists():
    print(f"[FAIL] No se encuentra {TPL}")
    sys.exit(1)

content = TPL.read_text(encoding="utf-8")
print(f"\n[1] Template: {TPL} ({len(content)} bytes)")

if ID_TARJETA in content:
    print("[SKIP] La tarjeta contextual ya existe")
    sys.exit(0)

bloque = None
for b in ["panel", "content", "main", "contenido"]:
    if f"{{% block {b} %}}" in content:
        bloque = b
        break

if bloque is None:
    print("[FAIL] No se encontro bloque (panel, content, main, contenido)")
    print("       Bloques detectados:")
    for m in re.finditer(r"{%\s*block\s+(\w+)", content):
        print(f"         - {m.group(1)}")
    sys.exit(1)

print(f"\n[2] Bloque detectado: '{bloque}'")

# Tarjeta contextual: analisis -> accion
tarjeta = """

    <div class="card border-warning mb-4 shadow-sm" id="tarjeta-acciones-estadisticas">
        <div class="card-body">
            <h5 class="card-title mb-2">
                <i class="fas fa-lightbulb text-warning"></i> ¿Y ahora qué hago con estos datos?
            </h5>
            <p class="card-text text-muted small mb-3">
                Tus estadísticas te dicen dónde estás. Aquí tienes ideas para mejorar:
            </p>
            <ul class="small mb-3 ps-3">
                <li><strong>Retención baja:</strong> repasa con <a href="{% url 'lectura:flashcards_sesion' %}">flashcards</a> (5 min al día).</li>
                <li><strong>Muchos errores:</strong> vuelve a leer los textos con menor acierto.</li>
                <li><strong>Progreso estancado:</strong> prueba una técnica del siguiente nivel MCER.</li>
                <li><strong>Tiempo alto:</strong> practica lectura rápida con textos cortos.</li>
            </ul>
            <div class="d-flex gap-2 flex-wrap">
                <a href="{% url 'lectura:flashcards_sesion' %}" class="btn btn-sm btn-primary">
                    <i class="fas fa-layer-group"></i> Repasar ahora
                </a>
                <a href="{% url 'lectura:flashcards_lectura' %}" class="btn btn-sm btn-outline-primary">
                    Ver catálogo de técnicas
                </a>
                <a href="{% url 'lectura:progreso' %}" class="btn btn-sm btn-outline-secondary">
                    Mi progreso de lectura
                </a>
            </div>
        </div>
    </div>
"""

marker = f"{{% block {bloque} %}}"
pos = content.find(marker)
if pos == -1:
    print(f"[FAIL] No se encontro '{marker}'")
    sys.exit(1)

pos_fin = pos + len(marker)
content = content[:pos_fin] + tarjeta + content[pos_fin:]

TPL.write_text(content, encoding="utf-8")
print(f"\n[3] [OK] Tarjeta contextual insertada")
print(f"    Nuevo tamano: {len(content)} bytes")

print("\n[4] Verificando manage.py check:")
import subprocess
r = subprocess.run(
    [sys.executable, "manage.py", "check"],
    capture_output=True, text=True
)
if r.returncode == 0:
    print("    [OK] manage.py check pasa")
else:
    print(f"    [FAIL] {r.stdout}")
    sys.exit(1)

print()
print("=" * 78)
print("*** TARJETA CONTEXTUAL INSTALADA ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/estudiante/estadisticas/")
print()
print("La tarjeta conecta ANALISIS -> ACCION:")
print("  - Explica que significa cada metrica")
print("  - Sugiere acciones concretas")
print("  - Enlaza a flashcards, catalogo y progreso")