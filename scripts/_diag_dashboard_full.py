"""_diag_dashboard_full.py - Diagnostico completo del dashboard /estudiante/ (Fase 0)

Supone "estudiante sin progreso" y verifica que el HTML renderizado sea coherente.
Cubre: datos, contradicciones, estructura HTML, CSS/JS, empty states, encoding.

Modo: read-only (solo GETs a /estudiante/). No modifica DB.
"""
import sys, os, re, json
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from django.apps import apps
from pathlib import Path

U = get_user_model()
OK, WARN, FAILS, INFO = [], [], [], []

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

def safe_count(model_name, **filters):
    try:
        M = apps.get_model("core", model_name)
        return M.objects.filter(**filters).count()
    except LookupError:
        return None

# ═══════════════════════════════════════════════════════════════════
# A. SETUP: elegir un estudiante "sin progreso"
# ═══════════════════════════════════════════════════════════════════
header("A", "SETUP - elegir estudiante sin progreso")

Inscripcion = None
ProgresoUsuario = None
for m in ("Inscripcion", "ProgresoUsuario", "RespuestaLectura"):
    try:
        globals()[m] = apps.get_model("core", m)
    except LookupError:
        globals()[m] = None

candidatos = U.objects.filter(username__startswith="testest").order_by("id")
target = None
for u in candidatos[:20]:
    n_insc = Inscripcion.objects.filter(estudiante=u).count() if Inscripcion else 0
    n_prog = ProgresoUsuario.objects.filter(usuario=u).count() if ProgresoUsuario else 0
    n_resp = RespuestaLectura.objects.filter(user=u).count() if RespuestaLectura else 0
    if n_insc == 0 and n_prog == 0 and n_resp == 0:
        target = u
        break

if not target:
    print("  [SKIP] No hay estudiante 'testest*' con 0 cursos/progreso/ejercicios")
    print("         Usando est_pilot_001 (puede tener datos del seed)")
    target = U.objects.filter(username="est_pilot_001").first()
    if not target:
        print("  [FAIL] No hay ningún estudiante disponible. Abortando.")
        sys.exit(1)

print(f"  Target: {target.username}")
n_insc = Inscripcion.objects.filter(estudiante=target).count() if Inscripcion else 0
n_prog = ProgresoUsuario.objects.filter(usuario=target).count() if ProgresoUsuario else 0
n_resp = RespuestaLectura.objects.filter(user=target).count() if RespuestaLectura else 0
n_cert = safe_count("CertificacionObtenida", user=target)
print(f"  Inscripciones:       {n_insc}")
print(f"  ProgresoUsuario:     {n_prog}")
print(f"  RespuestaLectura:    {n_resp}")
print(f"  CertificacionObtenida:{n_cert}")

if n_insc == 0 and n_prog == 0 and n_resp == 0:
    OK.append(f"Target {target.username} cumple supuesto 'sin progreso'")
else:
    WARN.append(f"Target {target.username} NO está limpio (insc={n_insc}, prog={n_prog}, resp={n_resp})")

# ═══════════════════════════════════════════════════════════════════
# B. RENDER /estudiante/
# ═══════════════════════════════════════════════════════════════════
header("B", "RENDER - GET /estudiante/")
c = Client(); c.force_login(target)
r = c.get("/estudiante/")
print(f"  HTTP:       {r.status_code}")
print(f"  Content-Type:{r.get('Content-Type')}")
print(f"  Bytes:      {len(r.content)}")
if r.status_code != 200:
    FAILS.append(f"/estudiante/ -> {r.status_code}")
    sys.exit(1)
if "charset=utf-8" not in (r.get("Content-Type") or "").lower():
    WARN.append(f"Content-Type sin charset=utf-8: {r.get('Content-Type')}")

html = r.content.decode("utf-8", errors="replace")

# ═══════════════════════════════════════════════════════════════════
# C. CONTRADICCIONES DE DATOS vs HTML
# ═══════════════════════════════════════════════════════════════════
header("C", "CONTRADICCIONES - datos vs HTML")

# C1. ¿Hay "Tareas pendientes"?
m_tar = re.search(r"Tareas pendientes\s*[\(\s]*(\d+)", html, re.I)
if m_tar:
    n_tar = int(m_tar.group(1))
    print(f"  Tareas pendientes en HTML: {n_tar}")
    if n_insc == 0 and n_tar > 0:
        FAILS.append(f"H2: {n_tar} tareas pendientes sin inscripción")
        for m in re.finditer(r'<li[^>]*>([^<]{10,80})</li>', html)[:0]:
            pass
        # Listar los títulos de tareas (heurística)
        tareas = re.findall(r'([A-Z][^<\n]{10,80})\s*·\s*(lectura|Práctica|práctica)', html)
        for t, tipo in tareas[:5]:
            print(f"    - {t.strip()} · {tipo}")
    elif n_insc > 0:
        INFO.append(f"Estudiante tiene {n_insc} inscripciones, {n_tar} tareas es plausible")
    else:
        OK.append("Sin tareas pendientes con 0 cursos")
else:
    OK.append("No aparece bloque 'Tareas pendientes'")

# C2. ¿Hay "Evaluaciones disponibles"?
m_eval = re.search(r"Evaluaciones disponibles\s*[\(\s]*(\d+)", html, re.I)
if m_eval:
    n_eval = int(m_eval.group(1))
    print(f"  Evaluaciones disponibles en HTML: {n_eval}")
    if n_insc == 0 and n_eval > 0:
        FAILS.append(f"H3: {n_eval} evaluaciones disponibles sin curso inscrito")
        evals = re.findall(r'Evaluaci[oó]n\s+\w+\s*-\s*curso-\d+', html)
        for e in evals[:6]:
            print(f"    - {e}")
    else:
        OK.append("Evaluaciones coherentes con inscripciones")

# C3. ¿Hay certificados?
m_cert = re.search(r"Certificados[:\s]*(\d+)", html)
if m_cert:
    n_cert_html = int(m_cert.group(1))
    print(f"  Certificados en HTML: {n_cert_html} (DB: {n_cert})")
    if n_cert_html > 0 and (n_prog == 0 and n_insc == 0):
        cert_names = re.findall(r'Certificaci[oó]n[:\s]+([A-Z][^<\n]{5,50})', html)
        for name in cert_names[:3]:
            print(f"    - {name.strip()}")
        FAILS.append(f"H1: {n_cert_html} certificado(s) sin progreso ni cursos")
    else:
        OK.append("Certificados coherentes")

# C4. ¿Tasa de aciertos?
if n_resp == 0:
    if re.search(r"0%\s*<", html) or re.search(r">\s*0%\s*<", html):
        FAILS.append("H8: '0%' mostrado sin ejercicios hechos")
    elif "—" in html or "Sin datos" in html or "Aún sin" in html or "aun" in html.lower():
        OK.append("Tasa de aciertos correcta (— o sin datos)")
    else:
        WARN.append("Tasa de aciertos: no se encontró '—' ni '0%'")

# C5. Total MCER
from core.models_lectura import TecnicaLectura
total = TecnicaLectura.objects.count()
b1 = TecnicaLectura.objects.filter(nivel_mcer="B1").count()
print(f"  Total MCER DB: {total}  |  B1: {b1}")
if total != 600:
    FAILS.append(f"H5: total MCER {total} != 600")
if b1 != 100:
    FAILS.append(f"H5: B1 {b1} != 100")
m_mcer = re.search(r"Recorrido MCER[^<]*?(\d{3,4})\s*t", html)
if m_mcer:
    n_mcer_html = int(m_mcer.group(1))
    print(f"  Total MCER HTML: {n_mcer_html}")
    if n_mcer_html != 600:
        WARN.append(f"HTML dice {n_mcer_html}, DB dice {total}")

# ═══════════════════════════════════════════════════════════════════
# D. ENCODING / MOJIBAKE
# ═══════════════════════════════════════════════════════════════════
header("D", "ENCODING / MOJIBAKE")
patrones_malos = ["A1?C2", "t?cnicas", "aun ", "todav?a", "�"]
encontrados = [p for p in patrones_malos if p in html]
if encontrados:
    print(f"  [FAIL] Mojibake detectado: {encontrados}")
    FAILS.append(f"H6: mojibake {encontrados}")
else:
    print("  [OK] Sin mojibake obvio")
    OK.append("Sin mojibake")

# ═══════════════════════════════════════════════════════════════════
# E. ESTRUCTURA HTML (secciones, empty states)
# ═══════════════════════════════════════════════════════════════════
header("E", "ESTRUCTURA HTML")
n_h2 = len(re.findall(r"<h2", html, re.I))
n_h3 = len(re.findall(r"<h3", html, re.I))
n_h4 = len(re.findall(r"<h4", html, re.I))
n_sections = len(re.findall(r"<section", html, re.I))
n_cards = len(re.findall(r'class="[^"]*card[^"]*"', html))
print(f"  <section>: {n_sections}")
print(f"  <h2>: {n_h2}  <h3>: {n_h3}  <h4>: {n_h4}")
print(f"  .card:    {n_cards}")

empties = ["Sin logros", "Sin datos", "Sin evaluaciones", "Sin logros todavía"]
found_empties = [e for e in empties if e in html]
if len(found_empties) >= 3:
    FAILS.append(f"H7: {len(found_empties)} empty states consecutivos {found_empties}")
    print(f"  [FAIL] {len(found_empties)} empty states: {found_empties}")
else:
    print(f"  Empty states: {found_empties or '(ninguno)'}")

# ═══════════════════════════════════════════════════════════════════
# F. CSS / JS (assets cargados)
# ═══════════════════════════════════════════════════════════════════
header("F", "CSS / JS cargados")
css_links = re.findall(r'<link[^>]+rel="stylesheet"[^>]*>', html, re.I)
js_scripts = re.findall(r'<script[^>]+src="([^"]+)"', html, re.I)
js_inline = len(re.findall(r'<script[^>]*>(?!\s*</script)', html, re.I)) - len(js_scripts)
print(f"  <link rel=stylesheet>: {len(css_links)}")
print(f"  <script src=...>:      {len(js_scripts)}")
print(f"  <script> inline:       {js_inline}")
for s in js_scripts[:8]:
    print(f"    - {s}")
for l in css_links[:8]:
    print(f"    - {re.search(r'href=\"([^\"]+)\"', l).group(1) if 'href' in l else l}")

if len(js_scripts) > 15:
    WARN.append(f"Muchos scripts JS: {len(js_scripts)}")
if len(css_links) > 15:
    WARN.append(f"Muchos CSS: {len(css_links)}")

# ═══════════════════════════════════════════════════════════════════
# G. ACCESIBILIDAD BÁSICA
# ═══════════════════════════════════════════════════════════════════
header("G", "ACCESIBILIDAD básica")
n_img = len(re.findall(r"<img\b", html, re.I))
n_img_no_alt = len(re.findall(r'<img\b(?![^>]*\balt=)[^>]*>', html, re.I))
n_labels = len(re.findall(r"<label", html, re.I))
n_inputs = len(re.findall(r"<input\b", html, re.I))
print(f"  <img>: {n_img} (sin alt: {n_img_no_alt})")
print(f"  <label>: {n_labels}  <input>: {n_inputs}")

if n_img > 0 and n_img_no_alt > 0:
    WARN.append(f"{n_img_no_alt} imágenes sin alt")
if n_inputs > 0 and n_labels == 0:
    WARN.append(f"{n_inputs} inputs sin <label>")

# ═══════════════════════════════════════════════════════════════════
# H. VEREDICTO
# ═══════════════════════════════════════════════════════════════════
header("H", "VEREDICTO")
for o in OK:    print(f"  [OK]   {o}")
for i in INFO:  print(f"  [INFO] {i}")
for w in WARN:  print(f"  [??]   {w}")
for f in FAILS: print(f"  [!!]   {f}")

print()
print(f"  Total: {len(OK)} OK / {len(WARN)} WARN / {len(FAILS)} FAIL")
if FAILS:
    print(f"\n  *** {len(FAILS)} hallazgo(s) para Fase A ***")
    sys.exit(1)
print("\n  *** Sin hallazgos bloqueantes ***")