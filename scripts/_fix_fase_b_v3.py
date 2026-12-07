"""_fix_fase_b_v3.py - Mueve HERO-ONBOARDING dentro de {% block panel %}
Usa indices directos (no regex). Idempotente.
"""
import sys, os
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
# A. Detectar posiciones
# ═══════════════════════════════════════════════════════════════════
header("A", "Posiciones en el template")

txt = TP.read_text(encoding="utf-8")
idx_block  = txt.find("{% block panel %}")
idx_hero   = txt.find("<!-- HERO-ONBOARDING -->")

print("  {% block panel %} en:", idx_block)
print(f"  <!-- HERO-ONBOARDING --> en: {idx_hero}")

if idx_hero < 0:
    print("  [SKIP] no existe HERO-ONBOARDING")
    sys.exit(0)
if idx_block < 0:
    print("  [FAIL] no existe {% block panel %}")
    sys.exit(1)

if idx_hero > idx_block:
    print("  [SKIP] hero ya esta DENTRO del block")
    sys.exit(0)

# ═══════════════════════════════════════════════════════════════════
# B. Extraer bloque hero (entre {% if %} y {% endif %})
# ═══════════════════════════════════════════════════════════════════
header("B", "Extrayendo bloque hero")

if_start = txt.rfind("{% if not kpis.cursos_activos %}", 0, idx_hero)
if if_start < 0:
    print("  [FAIL] no se encontro '{% if not kpis.cursos_activos %}' antes del hero")
    sys.exit(1)

endif_end = txt.find("{% endif %}", idx_hero)
if endif_end < 0:
    print("  [FAIL] no se encontro '{% endif %}' despues del hero")
    sys.exit(1)
endif_end += len("{% endif %}")

hero_block = txt[if_start:endif_end]
print(f"  [INFO] if_start={if_start}, endif_end={endif_end}")
print(f"  [INFO] bloque extraido: {len(hero_block)} chars")
print(f"  [INFO] primera linea: {hero_block.split(chr(10))[0]!r}")
print(f"  [INFO] ultima linea:  {hero_block.split(chr(10))[-1]!r}")

# ═══════════════════════════════════════════════════════════════════
# C. Quitar de donde esta + reinsertar dentro del block
# ═══════════════════════════════════════════════════════════════════
header("C", "Moviendo hero dentro del block")

txt = txt[:if_start] + txt[endif_end:]
# Recalcular posicion del block
idx_block = txt.find("{% block panel %}")
insert_pos = idx_block + len("{% block panel %}")
txt = txt[:insert_pos] + "\n" + hero_block + "\n" + txt[insert_pos:]
TP.write_text(txt, encoding="utf-8")
print("  [OK] hero movido dentro del block")

# ═══════════════════════════════════════════════════════════════════
# D. Verificar estructura nueva
# ═══════════════════════════════════════════════════════════════════
header("D", "Estructura nueva (L1-L20)")

for i, line in enumerate(TP.read_text(encoding="utf-8").split("\n")[:20], 1):
    print(f"  L{i:>3}: {line[:100]}")

# ═══════════════════════════════════════════════════════════════════
# E. Verificar render con 2 usuarios
# ═══════════════════════════════════════════════════════════════════
header("E", "Verificacion de render")

# E.1 Usuario CON progreso -> hero NO debe aparecer
u_pilot = U.objects.filter(username="est_pilot_001").first()
if u_pilot:
    c = Client(); c.force_login(u_pilot)
    r = c.get("/estudiante/")
    html = r.content.decode("utf-8", errors="replace")
    hero_pilot = "Empieza tu recorrido MCER" in html
    metas_pilot = "Meta próxima:" in html
    print(f"\n  est_pilot_001 (5 cursos):")
    print(f"    HTTP:          {r.status_code}")
    print(f"    hero visible:  {hero_pilot}  -> esperado False")
    print(f"    metas visible: {metas_pilot} -> esperado True")

# E.2 Usuario SIN progreso -> hero SI debe aparecer
u_test = None
try:
    with transaction.atomic():
        u_test = U.objects.create_user(username="__fase_b_v3__", password="x")
        c2 = Client(); c2.force_login(u_test)
        r2 = c2.get("/estudiante/")
        html2 = r2.content.decode("utf-8", errors="replace")
        hero_test = "Empieza tu recorrido MCER" in html2
        metas_test = "Meta próxima:" in html2
        print(f"\n  __fase_b_v3__ (0 cursos):")
        print(f"    HTTP:          {r2.status_code}")
        print(f"    hero visible:  {hero_test}  -> esperado True")
        print(f"    metas visible: {metas_test} -> esperado True")
        if hero_test:
            idx = html2.find("Empieza tu recorrido MCER")
            print(f"    snippet:       ...{html2[max(0,idx-40):idx+60]}...")
finally:
    if u_test:
        try: u_test.delete()
        except Exception: pass

# ═══════════════════════════════════════════════════════════════════
# F. Verificar import de Leccion (models_cursos, NO models_lectura)
# ═══════════════════════════════════════════════════════════════════
header("F", "Verificar diversificacion proximas")

from core.models_cursos import Leccion, ProgresoUsuario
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
    print(f"  Cursos distintos en proximas: {len({r['modulo__curso_id'] for r in _pc})} (esperado 5)")
    for r in _pc[:5]:
        print(f"    curso_id={r['modulo__curso_id']:>3}  primera_leccion={r['primera']}")

# ═══════════════════════════════════════════════════════════════════
# G. VEREDICTO
# ═══════════════════════════════════════════════════════════════════
header("G", "VEREDICTO")

failed = []
if u_pilot:
    if hero_pilot is True:
        failed.append("hero aparece con cursos > 0 (deberia NO aparecer)")
    if metas_pilot is not True:
        failed.append("metas NO aparecen en est_pilot_001")
if hero_test is not True:
    failed.append("hero NO aparece con cursos == 0 (deberia aparecer)")
if metas_test is not True:
    failed.append("metas NO aparecen en __fase_b_v3__")

if failed:
    print("  [FAIL]")
    for f in failed:
        print(f"    - {f}")
    sys.exit(1)
else:
    print("  [OK] Todos los checks pasan")
    print("    - hero NO aparece si cursos > 0")
    print("    - hero SI aparece si cursos == 0")
    print("    - metas aparecen en ambos")
    print("\n  *** Fase B lista para commit ***")