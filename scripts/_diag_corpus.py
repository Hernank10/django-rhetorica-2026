"""
DIAGNOSTICO COMPLETO: /corpus/
- Template, bloque, URLs, modelo, tamano del corpus
- Links internos que ya existen en la pagina
- Oportunidades para la tarjeta contextual
"""
import os
import sys
import re
import inspect
from pathlib import Path

sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()

from django.urls import resolve, reverse, NoReverseMatch, get_resolver

print("=" * 78)
print("DIAGNOSTICO: /corpus/")
print("=" * 78)

# ══════════════════════════════════════════════════════════════════
# [1] URL y vista
# ══════════════════════════════════════════════════════════════════
print("\n[1] URL y vista de /corpus/")
try:
    match = resolve("/corpus/")
    print(f"    view:      {match.func.__name__}")
    print(f"    modulo:    {match.func.__module__}")
    print(f"    url_name:  {match.url_name}")
    print(f"    namespace: {match.namespace or '(vacio)'}")
    print(f"    args:      {match.args}")
    print(f"    kwargs:    {match.kwargs}")
except Exception as e:
    print(f"    [FAIL] No se resuelve: {e}")
    sys.exit(1)

# ══════════════════════════════════════════════════════════════════
# [2] Template (regex robusto)
# ══════════════════════════════════════════════════════════════════
print("\n[2] Template")
try:
    src = inspect.getsource(match.func)
    # Buscar render, TemplateResponse, render_to_string
    renders = re.findall(
        r'render\s*\(\s*request\s*,\s*["\']([^"\']+)["\']',
        src, re.DOTALL
    )
    if not renders:
        renders = re.findall(
            r'(?:TemplateResponse|render_to_string)\s*\(\s*(?:request\s*,\s*)?["\']([^"\']+)["\']',
            src, re.DOTALL
        )

    if not renders:
        print("    [FAIL] No se detecto template en render()")
        print("    Primeras 30 lineas de la vista:")
        for line in src.split("\n")[:30]:
            print(f"      {line}")
    else:
        for r in renders:
            for prefix in ["core/templates/", ""]:
                p = Path(prefix + r) if prefix else Path(r)
                if p.exists():
                    size = p.stat().st_size
                    print(f"    [OK] Template: {p}")
                    print(f"         Tamano: {size} bytes")
                    break
except Exception as e:
    print(f"    [WARN] No se pudo leer la vista: {e}")

# ══════════════════════════════════════════════════════════════════
# [3] URLs relacionadas con corpus/KWIC/frecuencias
# ══════════════════════════════════════════════════════════════════
print("\n[3] URLs relacionadas con corpus, KWIC, frecuencias, n-gramas")
resolver = get_resolver()

def walk(patterns, prefix=""):
    rows = []
    for p in patterns:
        if hasattr(p, "url_patterns"):
            ns = getattr(p, "namespace", "") or ""
            new_prefix = prefix + str(p.pattern) + (f"[{ns}]/" if ns else "")
            rows.extend(walk(p.url_patterns, new_prefix))
        else:
            full = prefix + str(p.pattern)
            name = getattr(p, "name", None)
            if name:
                rows.append((full, name, getattr(p.callback, "__name__", "?")))
    return rows

all_urls = walk(resolver.url_patterns)
keywords = ["corpus", "kwic", "concordanc", "frecuenc", "ngrama", "n-grama", "estadistic", "contexto"]
hits = [(f, n, cb) for f, n, cb in all_urls if any(k in f.lower() or k in n.lower() for k in keywords)]

if hits:
    for f, n, cb in hits:
        print(f"    {f:<55} name={n:<30} cb={cb}")
else:
    print("    (ninguna URL relacionada)")

# ══════════════════════════════════════════════════════════════════
# [4] Links internos que ya existen en el template
# ══════════════════════════════════════════════════════════════════
print("\n[4] Links y URLs referenciadas en el template")
tpl_path = None
for r in (renders if 'renders' in dir() else []):
    for prefix in ["core/templates/", ""]:
        p = Path(prefix + r) if prefix else Path(r)
        if p.exists():
            tpl_path = p
            break
    if tpl_path:
        break

if tpl_path:
    txt = tpl_path.read_text(encoding="utf-8")
    urls_en_template = re.findall(r"{%\s*url\s+['\"]([^'\"]+)['\"]", txt)
    if urls_en_template:
        print(f"    URLs en el template ({len(urls_en_template)}):")
        for u in sorted(set(urls_en_template)):
            try:
                resolved = reverse(u)
                print(f"      [OK]   {{% url '{u}' %}} -> {resolved}")
            except NoReverseMatch:
                print(f"      [FAIL] {{% url '{u}' %}} -> NO RESUELVE")
    else:
        print("    (no hay {% url %} en el template)")

    # Bloques
    bloques = re.findall(r"{%\s*block\s+(\w+)", txt)
    print(f"    Bloques: {bloques}")
    extends = re.search(r"{%\s*extends\s+['\"]([^'\"]+)", txt)
    if extends:
        print(f"    extends: '{extends.group(1)}'")
else:
    print("    (template no localizado)")

# ══════════════════════════════════════════════════════════════════
# [5] Tamano del corpus (fuentes y frecuencias)
# ══════════════════════════════════════════════════════════════════
print("\n[5] Tamano del corpus")
try:
    # Buscar el modelo del corpus
    from django.apps import apps
    for model in apps.get_models():
        label = model._meta.label
        if "corpus" in label.lower() or "contenido" in label.lower() or "item" in label.lower():
            try:
                count = model.objects.count()
                print(f"    {label}: {count} registros")
            except Exception:
                pass
except Exception as e:
    print(f"    [WARN] {e}")

# Intentar importar modelos especificos
try:
    from core.models_corpus import CorpusItem, CorpusFuente
    print(f"    CorpusItem: {CorpusItem.objects.count()} registros")
    fuentes = CorpusItem.objects.values("fuente").annotate(n=__import__("django.db.models", fromlist=["Count"]).Count("id")).order_by("-n")
    print("    Fuentes:")
    for f in fuentes:
        print(f"      {f['fuente']:<35} {f['n']:>6}")
except ImportError:
    print("    (no hay core.models_corpus)")

# ══════════════════════════════════════════════════════════════════
# [6] Test client: verificar que /corpus/ responde
# ══════════════════════════════════════════════════════════════════
print("\n[6] Test client")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_corpus_diag", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_corpus_diag", password="Test1234!")

urls_a_probar = [
    "/corpus/",
    "/corpus/concordancia/",
    "/corpus/frecuencias/",
    "/corpus/estadisticas/",
    "/corpus/ngramas/",
]

for url in urls_a_probar:
    try:
        r = c.get(url)
        print(f"    {url:<35} -> {r.status_code}")
    except Exception as e:
        print(f"    {url:<35} -> EXC {e}")

u.delete()

# ══════════════════════════════════════════════════════════════════
# [7] Recomendaciones para la tarjeta contextual
# ══════════════════════════════════════════════════════════════════
print("\n[7] Recomendaciones para la tarjeta")
print("""
    Segun el contenido de la pagina /corpus/, la tarjeta deberia:

    1. Explicar que es un CORPUS LINGUISTICO
       - Conjunto estructurado de textos reales
       - Base empirica para estudiar la lengua

    2. Explicar las 4 herramientas disponibles
       - KWIC (Key Word In Context): concordancia
       - Frecuencias: distribucion de palabras
       - Estadisticas: resumen del corpus
       - N-gramas: secuencias frecuentes

    3. Mostrar la composicion actual (dinamica)
       - 8 fuentes: teoria, ejemplo, enunciado, respuesta, flashcard, etimologia
       - 3915 items totales (o el numero actual)
       - Top palabras: de, la, el, en, y, que...

    4. Conectar con herramientas relacionadas
       - POS (/pos/)
       - Sintaxis (/sintaxis/)
       - Redaccion (/redaccion/)

    5. CTA a las 4 secciones
""")

print()
print("=" * 78)
print("*** DIAGNOSTICO COMPLETO ***")
print("=" * 78)