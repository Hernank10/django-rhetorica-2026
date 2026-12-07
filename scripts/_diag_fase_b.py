"""_diag_fase_b.py - Diagnostico Fase B: hero + proximas + metas (solo lectura)"""
import sys, os, re
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from pathlib import Path

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

# ── A. VISTA: proximas lecciones ──
header("A", "views_estudiante.py — bloque de 'proximas' lecciones")
vp = Path("core/views_estudiante.py")
if not vp.exists():
    print("  [FAIL] no existe"); sys.exit(1)
txt_vp = vp.read_text(encoding="utf-8")
# Buscar el bloque proximas (multilinea)
m = re.search(r"(proximas?\s*=\s*Leccion\.objects[^\n]*(?:\n[^\n]+){0,10})", txt_vp)
if m:
    bloque = m.group(1)
    print(f"  [OK] bloque encontrado ({len(bloque)} chars):")
    for line in bloque.split("\n"):
        print(f"    | {line.rstrip()}")
else:
    print("  [MISS] no se encontro 'proximas = Leccion.objects'")
    # Buscar alternativas
    for pat in (r"proximas\w*\s*=", r"Leccion\.objects\.filter"):
        hits = [(i, l) for i, l in enumerate(txt_vp.split("\n"), 1) if re.search(pat, l)]
        print(f"  Patron {pat!r}: {len(hits)} hits")
        for i, l in hits[:5]:
            print(f"    L{i}: {l.strip()[:100]}")

# ── B. VISTA: cursos_activos en context ──
header("B", "views_estudiante.py — 'cursos_activos' en context")
m = re.search(r"['\"]cursos_activos['\"]\s*:\s*([^\n,}]+)", txt_vp)
if m:
    print(f"  [OK] {m.group(0)[:120]}")
else:
    print("  [WARN] no encontrado en context (puede llamarse distinto)")

# ── C. TEMPLATE: hero (¿existe ya?) ──
header("C", "dashboard.html — ¿ya hay hero de onboarding?")
tp = Path("core/templates/core/estudiante/dashboard.html")
txt_tp = tp.read_text(encoding="utf-8")
for pat in ("Bienvenido", "Empieza tu recorrido", "Empieza con A1", "cursos_activos == 0", "if not cursos_activos"):
    hits = [i for i, l in enumerate(txt_tp.split("\n"), 1) if pat in l]
    print(f"  {pat!r}: {len(hits)} hits {hits[:5]}")

# ── D. TEMPLATE: barra MCER (ancla para metas) ──
header("D", "dashboard.html — bloque de la barra MCER")
for i, line in enumerate(txt_tp.split("\n"), 1):
    if any(k in line for k in ("Recorrido MCER", "A1→C2", "A1?C2", "mcer", "MCER A1")):
        print(f"  L{i}: {line.strip()[:100]}")

# ── E. TEMPLATE: primeras lineas del block content ──
header("E", "dashboard.html — inicio del bloque principal")
lines = txt_tp.split("\n")
for i, line in enumerate(lines, 1):
    if "{% block" in line:
        print(f"  L{i}: {line.strip()[:100]}")
        # Mostrar 2 lineas siguientes
        for j in range(i, min(i+3, len(lines))):
            print(f"  L{j+1}: {lines[j].strip()[:100]}")

# ── F. VISTA: kpis (para saber qué está disponible) ──
header("F", "views_estudiante.py — kpis del context")
m = re.search(r"['\"]kpis['\"]\s*:\s*\{([^}]+)\}", txt_vp)
if m:
    print(f"  [OK] kpis encontrado:")
    for line in m.group(1).split("\n")[:15]:
        if line.strip(): print(f"    {line.strip()[:100]}")
else:
    # Buscar asignacion a kpis
    for i, line in enumerate(txt_vp.split("\n"), 1):
        if "kpis" in line.lower() and ("=" in line or ":" in line):
            print(f"  L{i}: {line.strip()[:100]}")

print("\n[DIAG] Completo. Pega esta salida para dar el bloque de Fase B.")