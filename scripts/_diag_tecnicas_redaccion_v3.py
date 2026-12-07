"""
_diag_tecnicas_redaccion_v3.py
Encuentra POR QUE el for-loop del template no itera.
"""
import sys, os, re, inspect
from pathlib import Path

print("=" * 78)
print("DIAGNOSTICO v3: por que el for-loop no itera")
print("=" * 78)

cwd = Path.cwd()
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django
django.setup()


# ══════════════════════════════════════════════════════════════════
# [1] Template completo con números de línea
# ══════════════════════════════════════════════════════════════════
print(f"\n[1] Template COMPLETO core/redaccion/tecnicas.html")

tpl_path = cwd / "core" / "templates" / "core" / "redaccion" / "tecnicas.html"
tpl = tpl_path.read_text(encoding="utf-8")
lines = tpl.split("\n")

print(f"    {len(lines)} lineas, {len(tpl)} chars")
print(f"    {'-'*74}")

# Imprimir solo las líneas relevantes (bloques, for, if, empty, tabla)
RELEVANT = re.compile(
    r"\{%\s*(for|if|else|elif|empty|block|extends|include)\s|"
    r"<tbody|<thead|<table|No hay|t\.titulo|t\.tipo|t\.nivel|t\.categoria"
)
for i, line in enumerate(lines, 1):
    if RELEVANT.search(line):
        # Contexto: 2 líneas antes y 2 después
        start = max(0, i - 3)
        end = min(len(lines), i + 2)
        print(f"\n    === línea {i} ===")
        for j in range(start, end):
            marker = ">>>" if j == i-1 else "   "
            print(f"    {marker} {j+1:>4}: {lines[j]}")

print(f"\n    {'-'*74}")


# ══════════════════════════════════════════════════════════════════
# [2] Estructura de bloques del template
# ══════════════════════════════════════════════════════════════════
print(f"\n[2] Estructura del template")

# Buscar extends
m = re.search(r"{%\s*extends\s+['\"]([^'\"]+)['\"]", tpl)
if m:
    print(f"    extends: {m.group(1)}")

# Bloques
bloques = re.findall(r"{%\s*block\s+(\w+)", tpl)
print(f"    blocks: {bloques}")

# For loops
fors = re.findall(r"{%\s*for\s+(\w+(?:\s*,\s*\w+)?)\s+in\s+(\w+)", tpl)
print(f"    for loops:")
for var, iterable in fors:
    print(f"      for {var} in {iterable}")

# Ifs
ifs = re.findall(r"{%\s*if\s+([^%]+)%}", tpl)
print(f"    if conditions:")
for cond in ifs[:10]:
    print(f"      {cond.strip()}")

# Empty
if "{% empty %}" in tpl:
    print(f"    TIENE {{% empty %}}")

# ¿Hay "No hay técnicas"?
if "No hay técnicas" in tpl or "No hay tecnicas" in tpl:
    print(f"    TIENE texto 'No hay técnicas'")

# ══════════════════════════════════════════════════════════════════
# [3] Ejecutar el view paso a paso con prints de debug
# ══════════════════════════════════════════════════════════════════
print(f"\n[3] Ejecucion paso a paso del view")

from django.apps import apps
from django.db.models import Count

# Replicar la lógica EXACTA del view
Ejercicio = apps.get_model("core", "EjercicioLinguistico")
print(f"    Ejercicio = {Ejercicio}")
print(f"    Ejercicio.__name__ = {Ejercicio.__name__}")
print(f"    Ejercicio._meta.label = {Ejercicio._meta.label}")
print(f"    Ejercicio.objects.count() = {Ejercicio.objects.count()}")

qs_base = Ejercicio.objects.filter(es_redaccion=True)
print(f"\n    qs_base = Ejercicio.objects.filter(es_redaccion=True)")
print(f"    qs_base.count() = {qs_base.count()}")
print(f"    qs_base.query = {qs_base.query}")

# Mostrar 3 primeros
print(f"\n    3 primeros registros de qs_base:")
for obj in qs_base[:3]:
    print(f"      pk={obj.pk} titulo={obj.titulo[:40]!r} "
          f"tipo_redaccion={obj.tipo_redaccion!r} nivel={obj.nivel}")

# Simular los filtros del view (sin request.GET → vacío)
tipo_sel = ""
nivel_sel = ""

qs = qs_base
print(f"\n    Sin filtros:")
print(f"    qs.count() = {qs.count()}")

if tipo_sel:
    qs = qs.filter(tipo_redaccion=tipo_sel)
if nivel_sel.isdigit():
    qs = qs.filter(nivel=int(nivel_sel))

qs = qs.order_by("id")
print(f"    qs.count() (despues de filtros) = {qs.count()}")

# Construir el context EXACTO
context = {
    "tecnicas": qs,
    "total": qs.count(),
    "total_global": qs_base.count(),
    "filtros": {"tipo": tipo_sel, "nivel": nivel_sel},
    "tipos_disponibles": sorted({t for t in qs_base.values_list("tipo_redaccion", flat=True) if t}),
    "niveles_disponibles": sorted({n for n in qs_base.values_list("nivel", flat=True) if n}),
}

print(f"\n    CONTEXT keys:")
for k in context.keys():
    v = context[k]
    if k in ("tecnicas",):
        print(f"      {k}: QuerySet, count={v.count() if hasattr(v, 'count') else '?'}")
    elif isinstance(v, list):
        print(f"      {k}: list, len={len(v)}")
    else:
        print(f"      {k}: {v}")


# ══════════════════════════════════════════════════════════════════
# [4] Simular el render real con RequestFactory
# ══════════════════════════════════════════════════════════════════
print(f"\n[4] Render real con RequestFactory")

from django.test import RequestFactory
rf = RequestFactory()
request = rf.get("/redaccion/tecnicas/")

try:
    from core.views_redaccion import tecnicas_dashboard
    response = tecnicas_dashboard(request)
    response.render()
    html = response.content.decode("utf-8", errors="replace")
    print(f"    status: {response.status_code}")
    print(f"    HTML: {len(html)} bytes")

    # Extraer tbody
    m = re.search(r"<tbody[^>]*>(.*?)</tbody>", html, re.DOTALL)
    if m:
        tbody = m.group(1)
        trs = re.findall(r"<tr[^>]*>", tbody)
        print(f"    <tr> en <tbody>: {len(trs)}")
        print(f"    primeros 300 chars del tbody:")
        print(f"    {tbody.strip()[:300]}")
    else:
        print(f"    [WARN] No se encontro <tbody>")

    # Buscar el "no hay"
    if "No hay técnicas" in html or "No hay tecnicas" in html:
        # Extraer contexto
        idx = html.find("No hay")
        print(f"\n    Contexto 'No hay':")
        print(f"    ...{html[max(0, idx-200):idx+200]}...")

except Exception as e:
    import traceback
    print(f"    [FAIL] {e}")
    traceback.print_exc()


# ══════════════════════════════════════════════════════════════════
# [5] Analizar por qué el for no itera
# ══════════════════════════════════════════════════════════════════
print(f"\n[5] ANALISIS: por que el for no itera")

# ¿Qué variables usa el for?
for_in = re.findall(r"{%\s*for\s+\w+\s+in\s+(\w+)", tpl)
print(f"    variables iteradas: {for_in}")

# ¿El view las pasa en el contexto?
for var in set(for_in):
    if var in context:
        v = context[var]
        n = len(v) if hasattr(v, "__len__") else "?"
        try:
            n = v.count() if hasattr(v, "count") else n
        except Exception:
            pass
        print(f"    '{var}' en context: SI ({type(v).__name__}, n={n})")
    else:
        print(f"    '{var}' en context: NO  ← ¡posible causa!")

# ¿Hay {% if tecnicas %} en el template?
if re.search(r"{%\s*if\s+tecnicas\s*%}", tpl):
    print(f"\n    Template tiene {{% if tecnicas %}}")
    print(f"    Si context['tecnicas'] esta vacio → no entra al for")

# Contar registros
print(f"\n    context['tecnicas'].count() = {context['tecnicas'].count()}")
print(f"    context['total'] = {context['total']}")


# ══════════════════════════════════════════════════════════════════
# [6] Verificar si hay otro template o vista
# ══════════════════════════════════════════════════════════════════
print(f"\n[6] Verificar si hay otro template o vista")

# ¿Existe otra vista con 'tecnicas'?
from django.urls import get_resolver, URLPattern, URLResolver
def walk(patterns, prefix=""):
    rows = []
    for p in patterns:
        if isinstance(p, URLPattern):
            full = prefix + str(p.pattern)
            if p.name and "tecnic" in p.name.lower():
                rows.append((full, p.name, p.callback.__module__, p.callback.__name__))
        elif isinstance(p, URLResolver):
            ns = p.namespace or ""
            rows.extend(walk(p.url_patterns, prefix + str(p.pattern) + (f"[{ns}]/" if ns else "")))
    return rows

resolver = get_resolver()
all_tec = walk(resolver.url_patterns)
print(f"    vistas con 'tecnic' en el nombre:")
for full, name, mod, func in all_tec:
    print(f"      {full:<40} name={name:<25} {mod}.{func}")


# ══════════════════════════════════════════════════════════════════
# [7] VEREDICTO
# ══════════════════════════════════════════════════════════════════
print(f"\n[7] VEREDICTO")

# Revisar si el for var no está en context
for var in set(for_in):
    if var not in context:
        print(f"    [BUG] La variable '{var}' del {{% for %}} NO esta en el context")
        print(f"    -> Arreglar: añadir '{var}': ... al context en el view")
        sys.exit(0)

# Revisar si context[var] está vacío pero DB tiene datos
if context["tecnicas"].count() == 0 and qs_base.count() > 0:
    print(f"    [BUG-QUERY] context['tecnicas'] vacio, pero qs_base tiene {qs_base.count()}")
    print(f"    -> Los filtros del view estan eliminando todo")

# Buscar si hay un {% if %} que bloquee
if re.search(r"{%\s*if\s+(?:not\s+)?tecnicas", tpl):
    print(f"    [CHECK] Template tiene {{% if tecnicas %}}. Verificar su valor")

# Todo bien
if context["tecnicas"].count() > 0 and context["total"] > 0:
    print(f"    [OK] El view devuelve {context['tecnicas'].count()} tecnicas")
    print(f"    Si el template muestra 'No hay', el problema es el template.")

print()
print("=" * 78)
print("*** FIN v3 ***")
print("=" * 78)