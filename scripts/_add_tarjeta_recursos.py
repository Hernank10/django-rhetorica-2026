"""
FIX: anade una tarjeta contextual a /recursos/ que explica
el ecosistema de recursos y como vincularlos a cursos.

Auto-detecta el template. Idempotente.
"""
import re
import sys
from pathlib import Path

ID_TARJETA = "tarjeta-como-usar-recursos"

# Candidatos de template de /recursos/
CANDIDATOS = [
    Path("core/templates/core/recursos/indice.html"),
    Path("core/templates/core/recursos/lista.html"),
    Path("core/templates/core/recursos/index.html"),
    Path("core/templates/core/recursos.html"),
    Path("core/templates/recursos/indice.html"),
    Path("core/templates/recursos/lista.html"),
    Path("core/templates/recursos/index.html"),
    Path("core/templates/recursos.html"),
]

print("=" * 78)
print("FIX: tarjeta contextual en /recursos/")
print("=" * 78)

# ── 1. Localizar template ─────────────────────────────────────
tpl = None
for c in CANDIDATOS:
    if c.exists():
        tpl = c
        break

# Buscar en todo core/templates si no esta en la lista
if tpl is None:
    print("\n[0] Buscando template en core/templates...")
    for html in Path("core/templates").rglob("*.html"):
        try:
            txt = html.read_text(encoding="utf-8", errors="replace")
            if ("recursos" in str(html).lower() and "buscar" in txt.lower()) or "recursos/objeto" in txt:
                tpl = html
                break
        except Exception:
            pass

if tpl is None:
    print("[FAIL] No se encontro el template de /recursos/")
    print("       Busca manualmente:")
    print("       Get-ChildItem core\\templates -Recurse -Filter *.html | Select-String -Pattern 'recursos' | Select-Object -First 10")
    sys.exit(1)

print(f"\n[1] Template: {tpl}")

content = tpl.read_text(encoding="utf-8")
print(f"    Tamano: {len(content)} bytes")

# ── 2. Idempotencia ───────────────────────────────────────────
if ID_TARJETA in content:
    print(f"\n[2] [SKIP] La tarjeta ya existe en {tpl.name}")
    sys.exit(0)

print(f"\n[2] [OK] La tarjeta no existe todavia")

# ── 3. Detectar bloque ────────────────────────────────────────
bloque = None
for b in ["panel", "content", "main", "contenido"]:
    if f"{{% block {b} %}}" in content:
        bloque = b
        break

if bloque is None:
    print(f"\n[3] [FAIL] No se encontro bloque (panel, content, main, contenido)")
    print("       Bloques detectados:")
    for m in re.finditer(r"{%\s*block\s+(\w+)", content):
        print(f"         - {m.group(1)}")
    sys.exit(1)

print(f"\n[3] [OK] Bloque detectado: '{bloque}'")

# ── 4. Construir tarjeta ──────────────────────────────────────
tarjeta = """

    <div class="card border-info mb-4 shadow-sm" id="tarjeta-como-usar-recursos">
        <div class="card-body">
            <h5 class="card-title mb-2">
                <i class="fas fa-book-reader text-info"></i> ¿Cómo aprovechar los recursos?
            </h5>
            <p class="card-text text-muted small mb-2">
                Cada recurso está vinculado a una técnica o curso. Desde aquí puedes:
            </p>
            <ol class="small mb-3 ps-3">
                <li>Buscar por nombre o tema (usa el <strong>buscador</strong> de arriba).</li>
                <li>Filtrar por <strong>categoría</strong> (Técnicas, Cuaderno, etc.).</li>
                <li>Ver el contenido completo en formato <strong>raw</strong> (Markdown).</li>
                <li><strong>Vincular</strong> el recurso a un curso para acceso rápido.</li>
            </ol>
            <div class="d-flex gap-2 flex-wrap">
                <a href="{% url 'estudiante:mis_cursos' %}" class="btn btn-sm btn-primary">
                    <i class="fas fa-graduation-cap"></i> Ver mis cursos
                </a>
                <a href="{% url 'ver_tecnicas' %}" class="btn btn-sm btn-outline-primary">
                    <i class="fas fa-list-check"></i> Explorar técnicas
                </a>
            </div>
        </div>
    </div>
"""

# ── 5. Insertar tras apertura del bloque ─────────────────────
marker = f"{{% block {bloque} %}}"
pos = content.find(marker)
if pos == -1:
    print(f"\n[4] [FAIL] No se encontro '{marker}'")
    sys.exit(1)

pos_fin = pos + len(marker)
content = content[:pos_fin] + tarjeta + content[pos_fin:]

tpl.write_text(content, encoding="utf-8")
print(f"\n[4] [OK] Tarjeta insertada en {tpl.name}")
print(f"    Nuevo tamano: {len(content)} bytes")

# ── 6. Verificar manage.py check ─────────────────────────────
print("\n[5] Verificando manage.py check:")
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

# ── 7. Verificar URLs referenciadas ──────────────────────────
print("\n[6] Verificando URLs referenciadas en la tarjeta:")
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()
from django.urls import reverse

for nombre in ["estudiante:mis_cursos", "ver_tecnicas"]:
    try:
        url = reverse(nombre)
        print(f"    [OK] {nombre} -> {url}")
    except Exception as e:
        print(f"    [WARN] {nombre} no resuelve: {e}")
        print(f"           La tarjeta tendra un enlace roto. Revisa el nombre.")

print()
print("=" * 78)
print("*** TARJETA CONTEXTUAL INSTALADA ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/recursos/")
print()
print("La tarjeta explica:")
print("  - Que son los recursos")
print("  - Como buscar, filtrar, ver raw, vincular")
print("  - Enlaces a mis cursos y tecnicas")