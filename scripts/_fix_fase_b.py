"""_fix_fase_b.py - Aplica Fase B: hero onboarding, diversificar proximas, metas MCER.
Idempotente: si ya esta aplicado, no hace nada.
"""
import sys, os, re, subprocess
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from pathlib import Path
from django.test import Client
from django.contrib.auth import get_user_model

TP = Path("core/templates/core/estudiante/dashboard.html")
VP = Path("core/views_estudiante.py")
U = get_user_model()

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

def show(prefix, txt, maxlen=200):
    s = txt if len(txt) <= maxlen else txt[:maxlen] + "..."
    print(f"  {prefix}: {s!r}")

# ═══════════════════════════════════════════════════════════════════
# B1 - HERO ONBOARDING
# ═══════════════════════════════════════════════════════════════════
header("B1", "Hero de onboarding (solo si kpis.cursos_activos == 0)")

txt = TP.read_text(encoding="utf-8")

if "HERO-ONBOARDING" in txt:
    print("  [SKIP] ya aplicado (idempotente)")
elif "{% block panel %}" not in txt:
    print("  [FAIL] no existe '{% block panel %}'")
    sys.exit(1)
else:
    HERO = """{% if not kpis.cursos_activos %}
<!-- HERO-ONBOARDING -->
<div class="card border-success mb-4 shadow-sm">
  <div class="card-body">
    <h4 class="card-title mb-2">👋 Empieza tu recorrido MCER</h4>
    <p class="mb-3">Aún no tienes cursos activos. Elige un punto de partida:</p>
    <a href="/gramatica/a1/" class="btn btn-success">Empezar con A1 →</a>
    <a href="/estudiante/cursos/" class="btn btn-outline-secondary ms-2">Ver todos los cursos</a>
  </div>
</div>
{% endif %}
{% block panel %}"""
    txt = txt.replace("{% block panel %}", HERO, 1)
    TP.write_text(txt, encoding="utf-8")
    print("  [OK] hero insertado tras '{% block panel %}'")

# ═══════════════════════════════════════════════════════════════════
# B2 - DIVERSIFICAR PROXIMAS EN views_estudiante.py
# ═══════════════════════════════════════════════════════════════════
header("B2", "Diversificar 'proximas' - 1 leccion por curso")

txt = VP.read_text(encoding="utf-8")

if "_ids_por_curso" in txt:
    print("  [SKIP] ya aplicado (idempotente)")
else:
    start_marker = "proximas = Leccion.objects.filter("
    end_marker = ').select_related("modulo__curso")[:5]'
    start_idx = txt.find(start_marker)
    if start_idx < 0:
        print(f"  [FAIL] no se encontro start_marker"); sys.exit(1)
    end_idx = txt.find(end_marker, start_idx)
    if end_idx < 0:
        print(f"  [FAIL] no se encontro end_marker"); sys.exit(1)
    end_idx += len(end_marker)
    print(f"  [INFO] bloque actual: {end_idx - start_idx} chars")
    show("  actual", txt[start_idx:end_idx], 200)

    NEW_PROX = """# Diversificar: 1 leccion NO completada por curso
    from django.db.models import Min as _Min
    _por_curso = list(
        Leccion.objects.filter(modulo__curso__estado="publicado")
        .exclude(id__in=ProgresoUsuario.objects.filter(
            usuario=u, completado=True
        ).values_list("leccion_id", flat=True))
        .values("modulo__curso_id")
        .annotate(primera=_Min("id"))
        .order_by("modulo__curso_id")[:5]
    )
    _ids_por_curso = [r["primera"] for r in _por_curso]
    proximas = Leccion.objects.filter(id__in=_ids_por_curso).select_related("modulo__curso")"""

    txt = txt[:start_idx] + NEW_PROX + txt[end_idx:]
    VP.write_text(txt, encoding="utf-8")
    print("  [OK] proximas diversificado (1 por curso, max 5)")

# ═══════════════════════════════════════════════════════════════════
# B4 - METAS CERCANAS
# ═══════════════════════════════════════════════════════════════════
header("B4", "Metas cercanas bajo la barra MCER")

txt = TP.read_text(encoding="utf-8")

if "META-PROXIMA-5" in txt:
    print("  [SKIP] ya aplicado (idempotente)")
else:
    ANCHOR = '{% for nivel, datos in mcer_progreso.niveles.items %}'
    if ANCHOR not in txt:
        print(f"  [FAIL] no existe anchor"); sys.exit(1)
    METAS = """<!-- META-PROXIMA-5 -->
            <div class="text-muted small mb-2" style="font-size: .85rem;">
              <strong>Meta próxima:</strong> 5 técnicas → Logro "Primeros pasos" ·
              25 → Insignia "A1 iniciado" ·
              100 → Certificado A1
            </div>
            {% for nivel, datos in mcer_progreso.niveles.items %}"""
    txt = txt.replace(ANCHOR, METAS, 1)
    TP.write_text(txt, encoding="utf-8")
    print("  [OK] metas insertadas antes del loop de niveles")

# ═══════════════════════════════════════════════════════════════════
# VERIFICACION
# ═══════════════════════════════════════════════════════════════════
header("VERIF", "Compilacion + render")

# 1. views_estudiante.py compila
r = subprocess.run([sys.executable, "-m", "py_compile", str(VP)], capture_output=True, text=True)
if r.returncode != 0:
    print(f"  [FAIL] views_estudiante.py no compila:\n{r.stderr}")
    sys.exit(1)
print("  [OK] views_estudiante.py compila")

# 2. est_pilot_001 (5 cursos) -> NO debe ver hero
u_pilot = U.objects.filter(username="est_pilot_001").first()
if u_pilot:
    c = Client(); c.force_login(u_pilot)
    r = c.get("/estudiante/")
    html = r.content.decode("utf-8", errors="replace")
    hero_visible = "Empieza tu recorrido MCER" in html
    metas_visible = "Meta próxima:" in html
    print(f"\n  est_pilot_001 (5 cursos):")
    print(f"    HTTP:         {r.status_code}")
    print(f"    hero visible: {hero_visible}  -> esperado False")
    print(f"    metas visible:{metas_visible} -> esperado True")
    if hero_visible:
        print(f"    [FAIL] hero aparece con cursos_activos > 0")
    if not metas_visible:
        print(f"    [WARN] metas no aparecen")

# 3. Usuario temporal sin progreso -> SI debe ver hero
from django.db import transaction
u_test = None
try:
    with transaction.atomic():
        u_test = U.objects.create_user(username="__fase_b_check__", password="x")
        c2 = Client(); c2.force_login(u_test)
        r2 = c2.get("/estudiante/")
        html2 = r2.content.decode("utf-8", errors="replace")
        hero_visible2 = "Empieza tu recorrido MCER" in html2
        print(f"\n  __fase_b_check__ (0 cursos):")
        print(f"    HTTP:         {r2.status_code}")
        print(f"    hero visible: {hero_visible2}  -> esperado True")
        if hero_visible2:
            print("    [OK] CTA de onboarding aparece para usuario sin progreso")
        else:
            print("    [FAIL] hero NO aparece para usuario sin progreso")
finally:
    if u_test:
        try: u_test.delete()
        except Exception: pass

# 4. Diversificacion: contar cursos distintos en proximas
if u_pilot:
    from core.models_lectura import Leccion
    from django.db.models import Min
    from core.models_cursos import ProgresoUsuario
    _pc = list(
        Leccion.objects.filter(modulo__curso__estado="publicado")
        .exclude(id__in=ProgresoUsuario.objects.filter(usuario=u_pilot, completado=True).values_list("leccion_id", flat=True))
        .values("modulo__curso_id").annotate(primera=Min("id")).order_by("modulo__curso_id")[:5]
    )
    cursos_distintos = len({r["modulo__curso_id"] for r in _pc})
    print(f"\n  Diversificacion proximas:")
    print(f"    Cursos distintos: {cursos_distintos} (esperado 5)")
    for r in _pc[:5]:
        print(f"    curso_id={r['modulo__curso_id']}  primera_leccion={r['primera']}")

print("\n[OK] Fase B aplicada. Revisa los [FAIL] arriba (si hay).")