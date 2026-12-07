"""
FIX: anade la tarjeta "Guia de certificados" al dashboard del estudiante.
No requiere django.setup(). Idempotente.
"""
import re
import sys
from pathlib import Path

TPL = Path("core/templates/core/estudiante/dashboard.html")

print("=" * 78)
print("FIX: tarjeta de guia en dashboard del estudiante")
print("=" * 78)

if not TPL.exists():
    print(f"[FAIL] No se encuentra {TPL}")
    sys.exit(1)

content = TPL.read_text(encoding="utf-8")
print(f"\n[1] Template: {TPL} ({len(content)} bytes)")

# ── 2. Verificar que no exista ya ──────────────────────────────
if "guia_certificados" in content or "Guia de certificados" in content:
    print("[SKIP] La tarjeta ya existe en el template")
    sys.exit(0)

# ── 3. Detectar bloque ────────────────────────────────────────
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

# ── 4. Construir tarjeta ──────────────────────────────────────
tarjeta = """

    <div class="card border-primary mb-4 shadow-sm" id="tarjeta-guia-certificados">
        <div class="card-body d-flex justify-content-between align-items-center flex-wrap gap-2">
            <div>
                <h5 class="card-title mb-1"><i class="fas fa-certificate"></i> Guia de certificados</h5>
                <p class="card-text text-muted mb-0 small">
                    Como obtener, verificar y descargar tus certificados. Para estudiantes, docentes, administradores y programadores.
                </p>
            </div>
            <a href="{% url 'lectura:guia_certificados' %}" class="btn btn-primary">
                Leer la guia <i class="fas fa-arrow-right"></i>
            </a>
        </div>
    </div>
"""

# ── 5. Insertar tras la apertura del bloque ─────────────────
marker = f"{{% block {bloque} %}}"
pos = content.find(marker)
if pos == -1:
    print(f"[FAIL] No se encontro '{marker}'")
    sys.exit(1)

pos_fin = pos + len(marker)
content = content[:pos_fin] + tarjeta + content[pos_fin:]

TPL.write_text(content, encoding="utf-8")
print(f"\n[3] [OK] Tarjeta insertada")
print(f"    Nuevo tamano: {len(content)} bytes")

# ── 6. Verificar con manage.py check ─────────────────────────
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
print("*** TARJETA INSTALADA ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/estudiante/")