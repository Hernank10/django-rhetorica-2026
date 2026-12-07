"""
FIX: anade una tarjeta contextual a /lectura/flashcards/ que explica
la diferencia entre el catalogo (esta pagina) y la sesion de repaso
(flashcards_sesion con carta flip + SM-2).

No toca la vista. Idempotente.
"""
import re
import sys
from pathlib import Path

TPL = Path("core/templates/core/lectura/flashcards_lectura.html")
ID_TARJETA = "tarjeta-como-repasar"

print("=" * 78)
print("FIX: tarjeta contextual en /lectura/flashcards/")
print("=" * 78)

if not TPL.exists():
    print(f"[FAIL] No se encuentra {TPL}")
    sys.exit(1)

content = TPL.read_text(encoding="utf-8")
print(f"\n[1] Template: {TPL} ({len(content)} bytes)")

if ID_TARJETA in content:
    print("[SKIP] La tarjeta ya existe")
    sys.exit(0)

# Detectar bloque (el template actual usa 'panel')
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

# Tarjeta: explica catalogo vs sesion
tarjeta = """

    <div class="card border-success mb-4 shadow-sm" id="tarjeta-como-repasar">
        <div class="card-body">
            <h5 class="card-title mb-2">
                <i class="fas fa-play-circle text-success"></i> ¿Cómo repasar con flashcards?
            </h5>
            <p class="card-text text-muted small mb-2">
                Este catálogo te muestra <strong>todas las técnicas disponibles</strong>.
                Pero para repasar de verdad, necesitas una <strong>sesión</strong>:
            </p>
            <ol class="small mb-3 ps-3">
                <li>Solo aparecen las cartas que te toca repasar <strong>hoy</strong>.</li>
                <li>Ves la <strong>teoría</strong> en el frente de la carta.</li>
                <li>Volteas para ver la <strong>regla + ejemplos</strong>.</li>
                <li>Calificas con <strong>No / Casi / Sí</strong>.</li>
                <li>El sistema calcula cuándo te la volverá a mostrar (SM-2).</li>
            </ol>
            <div class="d-flex gap-2 flex-wrap">
                <a href="{% url 'lectura:flashcards_sesion' %}" class="btn btn-success">
                    <i class="fas fa-play"></i> Iniciar sesión de repaso
                </a>
                <a href="{% url 'lectura:progreso' %}" class="btn btn-outline-secondary">
                    <i class="fas fa-chart-line"></i> Ver mi progreso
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
print("SIGUIENTE: recarga http://127.0.0.1:8000/lectura/flashcards/")
print()
print("La tarjeta explica:")
print("  - Catalogo (esta pagina) vs Sesion (flashcards_sesion)")
print("  - Como funciona el repaso SM-2")
print("  - Boton 'Iniciar sesion' -> /lectura/flashcards/sesion/")