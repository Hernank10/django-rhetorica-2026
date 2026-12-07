"""
_diag_guia_view_source.py
Imprime el codigo fuente completo de la vista guia_certificados y
extrae todos sus strings literales / f-strings / llamadas.

Solo lectura. NO modifica nada.
Genera: docs/DIAG_GUIA_VIEW_SOURCE.md
"""
import os
import sys
import re
import ast
import inspect
from pathlib import Path
from datetime import datetime

print("=" * 78)
print("VIEW SOURCE: guia_certificados")
print("=" * 78)

cwd = Path.cwd()
URL = "/lectura/guia-certificados/"

# Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django
django.setup()

from django.urls import resolve
match = resolve(URL)
view_func = match.func

print(f"\n[0] Metadata")
print(f"    view:      {view_func.__name__}")
print(f"    module:    {view_func.__module__}")
print(f"    url_name:  {match.url_name}")
print(f"    namespace: {match.namespace or '(vacio)'}")

try:
    view_file = Path(inspect.getfile(view_func)).resolve()
    print(f"    file:      {view_file}")
    print(f"    line:      {inspect.getsourcelines(view_func)[1]}")
except Exception as e:
    view_file = None
    print(f"    [WARN] {e}")

try:
    src = inspect.getsource(view_func)
except Exception as e:
    print(f"\n[FAIL] No se pudo leer el source: {e}")
    sys.exit(1)

print(f"    source:    {len(src)} chars, {len(src.splitlines())} lineas")


# ══════════════════════════════════════════════════════════════════
# Palabras que faltan por localizar
# ══════════════════════════════════════════════════════════════════
PALABRAS = {
    "codigo": 14, "verificacion": 9, "solucion": 5, "unico": 4,
    "certificacion": 4, "anadir": 2, "descripcion": 1, "tecnicos": 1,
    "emision": 1, "emitio": 1, "boton": 1, "digitos": 1, "catalogo": 1,
    "automatica": 1, "automaticos": 1, "envio": 1,
}
PATRON = re.compile(
    r"\b(" + "|".join(PALABRAS) + r")\b", re.IGNORECASE
)

# ══════════════════════════════════════════════════════════════════
# Imprimir source completo con numeros de linea
# ══════════════════════════════════════════════════════════════════
print(f"\n[1] Source completo de la vista")
print(f"    {'-'*74}")

src_lines = src.split("\n")
for i, line in enumerate(src_lines, 1):
    # Resaltar lineas con palabras perdidas
    marca = ""
    if PATRON.search(line):
        marca = "  <<< PALABRA PERDIDA"
    print(f"    {i:>4}: {line}{marca}")

print(f"    {'-'*74}")


# ══════════════════════════════════════════════════════════════════
# AST: todos los strings literales
# ══════════════════════════════════════════════════════════════════
print(f"\n[2] Strings literales en la vista (via AST)")

try:
    tree = ast.parse(src)
except SyntaxError as e:
    print(f"    [FAIL] No parsea: {e}")
    sys.exit(1)

strings = []
for node in ast.walk(tree):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        if len(node.value) >= 15:
            strings.append({
                "tipo": "str",
                "lineno": node.lineno,
                "value": node.value,
                "len": len(node.value),
            })
    elif isinstance(node, ast.JoinedStr):
        # f-string: concatenar fragmentos constantes
        fragments = []
        for sub in ast.walk(node):
            if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                fragments.append(sub.value)
        combined = "".join(fragments)
        if len(combined) >= 15:
            strings.append({
                "tipo": "f-string",
                "lineno": node.lineno,
                "value": combined,
                "len": len(combined),
            })

strings.sort(key=lambda x: -x["len"])
print(f"    total strings >= 15 chars: {len(strings)}")

if strings:
    print(f"\n    Strings con palabras perdidas:")
    encontrados = 0
    for s in strings:
        hits = list(PATRON.finditer(s["value"]))
        if hits:
            encontrados += 1
            palabras_en = sorted({h.group(1).lower() for h in hits})
            print(f"\n    L{s['lineno']}  ({s['len']} chars, {s['tipo']})")
            print(f"      palabras: {', '.join(palabras_en)}")
            print(f"      preview:  {s['value'][:150]}")

    if encontrados == 0:
        print(f"    (ninguno)")
        print(f"\n    [ALERTA] Ningun string de la vista contiene las palabras perdidas.")
        print(f"    -> El texto NO esta hardcoded en guia_certificados().")
    else:
        print(f"\n    [OK] {encontrados} string(s) con palabras perdidas")
else:
    print(f"    (sin strings >= 15 chars)")


# ══════════════════════════════════════════════════════════════════
# AST: llamadas y contexto
# ══════════════════════════════════════════════════════════════════
print(f"\n[3] Llamadas / contexto usado por la vista")

llamadas = set()
modelos_ref = set()
for node in ast.walk(tree):
    if isinstance(node, ast.Call):
        # Nombre de la funcion llamada
        if isinstance(node.func, ast.Name):
            llamadas.add(node.func.id)
        elif isinstance(node.func, ast.Attribute):
            # X.objects.all() -> "X.objects.all"
            chain = []
            cur = node.func
            while isinstance(cur, ast.Attribute):
                chain.append(cur.attr)
                cur = cur.value
            if isinstance(cur, ast.Name):
                chain.append(cur.id)
            llamadas.add(".".join(reversed(chain)))
    elif isinstance(node, ast.Name):
        # Referencias a modelos: nombres con inicial mayuscula y >4 chars
        if node.id and node.id[0].isupper() and len(node.id) > 4:
            modelos_ref.add(node.id)

print(f"    Llamadas detectadas: {len(llamadas)}")
for c in sorted(llamadas):
    print(f"      {c}")

if modelos_ref:
    print(f"\n    Posibles modelos referenciados:")
    for m in sorted(modelos_ref):
        print(f"      {m}")

# ══════════════════════════════════════════════════════════════════
# Rastrear de donde viene el texto
# ══════════════════════════════════════════════════════════════════
print(f"\n[4] Rastreando origen del texto renderizado")

# 4a) Verificar si la vista usa un modelo
if modelos_ref:
    print(f"\n    [H1] Posible contenido en BD:")
    for m in sorted(modelos_ref):
        try:
            from django.apps import apps
            model = None
            for app_model in apps.get_models():
                if app_model.__name__ == m:
                    model = app_model
                    break
            if model:
                try:
                    count = model.objects.count()
                    print(f"      [BD] {model._meta.label}: {count} registros")

                    # Buscar campos text largos
                    from django.db import models as dm
                    text_fields = [
                        f.name for f in model._meta.fields
                        if isinstance(f, (dm.TextField, dm.CharField))
                        and f.name not in ("id", "slug", "codigo")
                    ]
                    if text_fields:
                        print(f"           campos texto: {', '.join(text_fields)}")

                        # Escanear por palabras perdidas
                        for obj in model.objects.all()[:50]:
                            for field_name in text_fields:
                                try:
                                    val = getattr(obj, field_name, "")
                                except Exception:
                                    continue
                                if not isinstance(val, str) or len(val) < 30:
                                    continue
                                hits = PATRON.findall(val)
                                if hits:
                                    print(f"           [HIT] pk={obj.pk} field={field_name} "
                                          f"hits={len(hits)} palabras={set(h.lower() for h in hits)}")
                except Exception as e:
                    print(f"      [ERR] {e}")
            else:
                print(f"      {m}: no es un modelo Django registrado")
        except Exception as e:
            print(f"      [ERR] {e}")


# 4b) Verificar si importa un modulo local de strings
print(f"\n    [H2] Imports locales de strings:")

# Buscar imports en el file completo (no solo la funcion)
if view_file:
    view_src = view_file.read_text(encoding="utf-8", errors="replace")
    try:
        file_tree = ast.parse(view_src)
        for node in ast.walk(file_tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                mod = node.module
                if "certificad" in mod.lower() or "guia" in mod.lower() or "texto" in mod.lower():
                    print(f"      [IMPORT] {mod} (linea {node.lineno})")
                    for alias in node.names:
                        print(f"               {alias.name}")
    except Exception:
        pass


# 4c) Buscar en data/ especificamente
print(f"\n    [H3] Archivos en core/data/ relacionados con certificados:")
data_dir = cwd / "core" / "data"
if data_dir.is_dir():
    relacionados = []
    for py in data_dir.rglob("*.py"):
        if "certificad" in py.name.lower() or "guia" in py.name.lower():
            relacionados.append(py)
        else:
            # Contenido
            try:
                content = py.read_text(encoding="utf-8", errors="replace")
                # Solo si tiene MUCHAS palabras perdidas (no 1-2)
                hits = PATRON.findall(content)
                if len(hits) >= 10:
                    relacionados.append(py)
                    print(f"      [DATA-CONTENT] {py.name} ({len(hits)} hits)")
            except Exception:
                pass

    if not relacionados:
        print(f"      (ninguno)")
    else:
        for py in relacionados[:10]:
            print(f"      {py.name}")


# 4d) Buscar fixtures JSON con 'certificad'
print(f"\n    [H4] Fixtures/JSON con 'certificad':")
for pat in ["**/*.json", "**/*.yaml", "**/*.yml"]:
    for f in cwd.rglob(pat):
        if "node_modules" in str(f) or ".venv" in str(f) or "venv" in str(f):
            continue
        if "certificad" in f.name.lower():
            print(f"      {f.relative_to(cwd)}")
            continue
        try:
            content = f.read_text(encoding="utf-8", errors="replace")
            if "certificad" in content.lower() and PATRON.search(content):
                hits = len(PATRON.findall(content))
                if hits >= 5:
                    print(f"      [CONTENT] {f.relative_to(cwd)} ({hits} hits)")
        except Exception:
            pass


# ══════════════════════════════════════════════════════════════════
# Reporte
# ══════════════════════════════════════════════════════════════════
L = [
    "# View source: guia_certificados",
    "",
    f"**Generado:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
    f"**URL:** `{URL}`",
    f"**Modulo:** `{view_func.__module__}.{view_func.__name__}`",
    f"**Archivo:** `{view_file}`",
    f"**Source:** {len(src)} chars, {len(src_lines)} lineas",
    "",
    "---",
    "",
    "## 1. Source completo",
    "",
    "```python",
    src,
    "```",
    "",
    "---",
    "",
    "## 2. Strings con palabras perdidas",
    "",
]
encontrados = [(s, list(PATRON.finditer(s["value"]))) for s in strings]
encontrados = [(s, h) for s, h in encontrados if h]
if encontrados:
    for s, hits in encontrados:
        L.append(f"### L{s['lineno']} ({s['len']} chars, {s['tipo']})")
        L.append("")
        L.append(f"**Palabras:** {', '.join(sorted({h.group(1).lower() for h in hits}))}")
        L.append("")
        L.append("```")
        L.append(s["value"][:500])
        L.append("```")
        L.append("")
else:
    L.append("_(ninguno: el texto NO esta en la vista)_")
    L.append("")

L += ["", "---", "", "## 3. Llamadas / modelos", ""]
for c in sorted(llamadas):
    L.append(f"- `{c}`")
L.append("")
if modelos_ref:
    L.append("**Modelos referenciados:**")
    for m in sorted(modelos_ref):
        L.append(f"- `{m}`")
else:
    L.append("**Modelos:** _(ninguno)_")

OUT = cwd / "docs" / "DIAG_GUIA_VIEW_SOURCE.md"
OUT.parent.mkdir(exist_ok=True)
OUT.write_text("\n".join(L), encoding="utf-8")
print(f"\n[5] Reporte: {OUT}")
print(f"           {OUT.stat().st_size} bytes")


# ══════════════════════════════════════════════════════════════════
# Veredicto
# ══════════════════════════════════════════════════════════════════
print(f"\n[6] VEREDICTO")
if encontrados:
    print(f"    [VIEW] El texto esta EN LA VISTA (strings con palabras perdidas)")
    print(f"    Proximo paso: fix de strings del view (con AST)")
elif modelos_ref:
    print(f"    [BD] Posible contenido en modelos. Revisar [4]/[4a] arriba.")
    print(f"    Proximo paso: script de fix de BD")
else:
    print(f"    [DESCONOCIDO] No esta en la vista ni en modelos obvious.")
    print(f"    Proximo paso: revisar manualmente el HTML renderizado")
    print("    o buscar en templates con {% include %} dinamicos")

print()
print("=" * 78)
print("*** FIN DEL DIAGNOSTICO ***")
print("=" * 78)