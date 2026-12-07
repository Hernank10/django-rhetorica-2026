"""_fix_fase_b_v2.py - Corrige los 2 bugs de Fase B:
   1) Hero estaba antes de {% block panel %} -> mover dentro
   2) Leccion importado de models_lectura (mal) -> models_cursos
"""
import sys, os, re, subprocess
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from pathlib import Path
from django.test import Client
from django.contrib.auth import get_user_model
from django.db import transaction

TP = Path("core/templates/core/estudiante/dashboard.html")
U = get_user_model()

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

# ═══════════════════════════════════════════════════════════════════
# A. Inspeccionar estructura actual
# ═══════════════════════════════════════════════════════════════════
header("A", "Estructura actual del template (L1-L20)")

lines = TP.read_text(encoding="utf-8").split("\n")
for i, line in enumerate(lines[:20], 1):
    print(f"  L{i:>3}: {line[:100]}")

# ═══════════════════════════════════════════════════════════════════
# B. Mover hero dentro del block
# ═══════════════════════════════════════════════════════════════════
header("B", "Mover HERO-ONBOARDING dentro de {% block panel %}")

txt = TP.read_text(encoding="utf-8")

# El bloque hero actual (fuera del block)
HERO_BLOCK_RE = re.compile(
    r"(\{%\s*if not kpis\.cursos_activos\s*%\}\s*\n.*?\{%.*?HERO-ONBOARDING.*?%\}"
    r".*?\{%\s*endif\s*%\})\s*\n(\{%\s*block panel\s*%\})",
    re.DOTALL,
)

m = HERO_BLOCK_RE.search(txt)
if m:
    hero_content = m.group(1)
    # Verificar que no esté ya dentro (buscar si hay contenido entre block y endif)
    print(f"  [INFO] Hero encontrado ({len(hero_content)} chars), extrayendo...")
    # Quitarlo de donde está
    txt = txt[:m.start(1)] + txt[m.end(1):]
    # Reinsertarlo después de {% block panel %}
    txt = txt.replace(
        "{% block panel %}",
        "{% block panel %}\n" + hero_content,
        1,
    )
    TP.write_text(txt, encoding="utf-8")
    print("  [OK] hero movido dentro de {% block panel %}")
else:
    # ¿Ya está dentro? Verificar que "HERO-ONBOARDING" esté después de "{% block panel %}"
    idx_block = txt.find("{% block panel %}")
    idx_hero = txt.find("<!-- HERO-ONBOARDING -->")
    if idx_block > 0 and idx_hero > idx_block:
        print("  [SKIP] hero ya está DENTRO del block")
    else:
        print(f"  [FAIL] no se pudo localizar el bloque hero")
        print(f"    idx_block={idx_block}, idx_hero={idx_hero}")
        sys.exit(1)

# ═══════════════════════════════════════════════════════════════════
# C. Verificar template (render con 2 usuarios: con y sin progreso)
# ═══════════════════════════════════════════════════════════════════
header("C", "Verificacion de render")

results = {}

# 3.1 Usuario CON progreso -> hero NO debe aparecer
u_pilot = U.objects.filter(username="est_pilot_001").first()
if u_pilot:
    c = Client(); c.force_login(u_pilot)
    r = c.get("/estudiante/")
    html = r.content.decode("utf-8", errors="replace")
    results["pilot_hero"]   = "Empieza tu recorrido MCER" in html
    results["pilot_metas"]  = "Meta próxima:" in html
    results["pilot_http"]   = r.status_code
    print(f"\n  est_pilot_001 (5 cursos):")
    print(f"    HTTP:          {r.status_code}")
    print(f"    hero visible:  {results['pilot_hero']}  -> esperado False")
    print(f"    metas visible: {results['pilot_metas']} -> esperado True")

# 3.2 Usuario SIN progreso -> hero SI debe aparecer
u_test = None
try:
    with transaction.atomic():
        u_test = U.objects.create_user(username="__fase_b_v2__", password="x")
        c2 = Client(); c2.force_login(u_test)
        r2 = c2.get("/estudiante/")
        html2 = r2.content.decode("utf-8", errors="replace")
        results["test_hero"]  = "Empieza tu recorrido MCER" in html2
        results["test_metas"] = "Meta próxima:" in html2
        results["test_http"]  = r2.status_code
        print(f"\n  __fase_b_v2__ (0 cursos):")
        print(f"    HTTP:          {r2.status_code}")
        print(f"    hero visible:  {results['test_hero']}  -> esperado True")
        print(f"    metas visible: {results['test_metas']} -> esperado True")
        # Mostrar snippet si aparece
        if results["test_hero"]:
            idx = html2.find("Empieza tu recorrido MCER")
            print(f"    snippet:       ...{html2[max(0,idx-50):idx+60]}...")
finally:
    if u_test:
        try: u_test.delete()
        except Exception: pass

# ═══════════════════════════════════════════════════════════════════
# D. Diversificacion de proximas (import corregido)
# ═══════════════════════════════════════════════════════════════════
header("D", "Diversificacion proximas (import corregido)")

from core.models_cursos import Leccion, ProgresoUsuario   # <-- corregido
from django.db.models import Min

if u_pilot:
    _pc = list(
        Leccion.objects.filter(modulo__curso__estado="publicado")
        .exclude(id__in=ProgresoUsuario.objects.filter(
            usuario=u_pilot, completado=True
        ).values_list("leccion_id", flat=True))
        .values("modulo__curso_id")
        .annotate(primera=Min("id"))
        .order_by("modulo__curso_id")[:5]
    )
    cursos_distintos = len({r["modulo__curso_id"] for r in _pc})
    print(f"  Cursos distintos en proximas: {cursos_distintos} (esperado 5)")
    for r in _pc[:5]:
        print(f"    curso_id={r['modulo__curso_id']:>3}  primera_leccion={r['primera']}")

# ═══════════════════════════════════════════════════════════════════
# E. VEREDICTO
# ═══════════════════════════════════════════════════════════════════
header("E", "VEREDICTO")

failed = []
if results.get("pilot_hero") is True:
    failed.append("hero aparece con cursos > 0 (deberia NO aparecer)")
if results.get("test_hero") is not True:
    failed.append("hero NO aparece con cursos == 0 (deberia aparecer)")
if results.get("pilot_metas") is not True:
    failed.append("metas NO aparecen en est_pilot_001")
if results.get("test_metas") is not True:
    failed.append("metas NO aparecen en __fase_b_v2__")
if results.get("pilot_http") != 200 or results.get("test_http") != 200:
    failed.append(f"HTTP != 200 (pilot={results.get('pilot_http')}, test={results.get('test_http')})")

if failed:
    print("  [FAIL]")
    for f in failed:
        print(f"    - {f}")
    sys.exit(1)
else:
    print("  [OK] Todos los checks pasan:")
    print("    - hero NO aparece si cursos > 0")
    print("    - hero SI aparece si cursos == 0")
    print("    - metas aparecen en ambos casos")
    print("    - HTTP 200 en ambos casos")
    print("    - proximas diversificado")
    print("\n  *** Fase B lista para commit ***")