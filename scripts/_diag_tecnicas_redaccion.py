"""
_diag_tecnicas_redaccion.py
Diagnostico: por que /redaccion/tecnicas/ no muestra las tecnicas.

Solo lectura. Genera docs/DIAG_TECNICAS_REDACCION.md
"""
import sys
import re
import inspect
from pathlib import Path
from datetime import datetime

print("=" * 78)
print("DIAGNOSTICO: tecnicas de redaccion")
print("=" * 78)

cwd = Path.cwd()

import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django
django.setup()

from django.apps import apps
from django.urls import resolve


# ══════════════════════════════════════════════════════════════════
# [1] Modelos relacionados con "Tecnica"
# ══════════════════════════════════════════════════════════════════
print(f"\n[1] Modelos con 'tecnic' en el nombre")
tecnicas_models = []
for model in apps.get_models():
    label = model._meta.label
    if "tecnic" in label.lower():
        tecnicas_models.append(model)
        print(f"    {label}")

if not tecnicas_models:
    print(f"    [FAIL] No hay ningun modelo Tecnica* registrado")
    print(f"    Revisa apps.py / models.py")
    sys.exit(1)

# Para cada modelo: contar y campos
for model in tecnicas_models:
    print(f"\n    === {model._meta.label} ===")
    try:
        count = model.objects.count()
        print(f"    TOTAL registros: {count}")
    except Exception as e:
        print(f"    [ERR] {e}")
        continue

    # Campos
    print(f"    Campos:")
    for f in model._meta.fields:
        print(f"      {f.name:<25} {f.__class__.__name__}")

    # Distribuciones
    from django.db.models import Count
    # Detectar campos de interes
    field_names = {f.name for f in model._meta.fields}
    interesting = [f for f in ["tipo", "nivel", "area", "categoria", "categoría", "modulo", "modulo_id"]
                   if f in field_names]

    for field in interesting:
        print(f"\n    Por '{field}':")
        try:
            rows = list(model.objects.values(field).annotate(n=Count("id")).order_by("-n"))
            if not rows:
                print(f"      (sin datos)")
            for r in rows[:20]:
                print(f"      {r[field]!r:<30} {r['n']:>4}")
        except Exception as e:
            print(f"      [ERR] {e}")

    # Muestras
    print(f"\n    Muestras (3 registros):")
    try:
        for obj in model.objects.all()[:3]:
            print(f"      pk={obj.pk}")
            for f in model._meta.fields:
                if f.name in ("id", "pk"):
                    continue
                try:
                    val = getattr(obj, f.name, None)
                    if val is not None and str(val):
                        val_s = str(val)[:60]
                        print(f"        {f.name}: {val_s}")
                except Exception:
                    pass
    except Exception as e:
        print(f"      [ERR] {e}")

# ══════════════════════════════════════════════════════════════════
# [2] View: tecnicas_dashboard
# ══════════════════════════════════════════════════════════════════
print(f"\n[2] Vista de /redaccion/tecnicas/")

try:
    match = resolve("/redaccion/tecnicas/")
    view_func = match.func
    view_file = Path(inspect.getfile(view_func)).resolve()
    print(f"    view:   {view_func.__name__}")
    print(f"    file:   {view_file.relative_to(cwd)}")
    print(f"    module: {view_func.__module__}")
except Exception as e:
    print(f"    [FAIL] {e}")
    sys.exit(1)

try:
    src = inspect.getsource(view_func)
except Exception as e:
    print(f"    [FAIL] {e}")
    sys.exit(1)

print(f"\n    --- SOURCE ({len(src.splitlines())} lineas) ---")
for i, line in enumerate(src.split("\n"), 1):
    print(f"    {i:>4}: {line}")

# Buscar lineas clave
print(f"\n    --- ANALISIS ---")
patterns = {
    "total":         r"total\s*=",
    "filter()":      r"\.filter\(",
    "exclude()":     r"\.exclude\(",
    "objects.all":   r"\.objects\.all\(",
    "objects.count": r"\.objects\.count\(",
    "context":       r"render\s*\(",
    "getlist/GET":   r"request\.GET",
}
for name, pat in patterns.items():
    lineas = [i+1 for i, ln in enumerate(src.split("\n")) if re.search(pat, ln)]
    if lineas:
        print(f"    {name:<15} en lineas: {lineas}")

# Extraer el nombre del queryset que se pasa al template
print(f"\n    --- Posibles querysets pasados al template ---")
# Buscar en el render el dict de contexto
for m in re.finditer(r"render\s*\([^,]+,\s*['\"][^'\"]+['\"]\s*,\s*(\{.*?\})\s*\)", src, re.DOTALL):
    contexto = m.group(1)
    print(f"    {contexto[:300]}")


# ══════════════════════════════════════════════════════════════════
# [3] Archivos data/
# ══════════════════════════════════════════════════════════════════
print(f"\n[3] Archivos en core/data/")

data_dir = cwd / "core" / "data"
if data_dir.is_dir():
    data_files = sorted(data_dir.glob("*.py"))
    print(f"    {len(data_files)} archivos .py")
    for f in data_files[:20]:
        try:
            content = f.read_text(encoding="utf-8", errors="replace")
            n_chars = len(content)
            n_words = len(content.split())
            # Buscar "redaccion" o "redacción"
            n_redaccion = content.lower().count("redaccion") + content.lower().count("redacción")
            marca = " <<< contiene REDACCION" if n_redaccion > 0 else ""
            print(f"      {f.name:<40} {n_chars:>7} chars, {n_words:>5} words{marca}")
        except Exception:
            print(f"      {f.name}  [ERR]")
else:
    print(f"    [WARN] No existe {data_dir}")


# ══════════════════════════════════════════════════════════════════
# [4] Comando seed
# ══════════════════════════════════════════════════════════════════
print(f"\n[4] Comandos de management disponibles")

cmd_dir = cwd / "core" / "management" / "commands"
if cmd_dir.is_dir():
    for py in sorted(cmd_dir.glob("*.py")):
        if py.name == "__init__.py":
            continue
        name = py.stem
        try:
            content = py.read_text(encoding="utf-8", errors="replace")
            n_tecnicas = content.lower().count("tecnica")
            n_redaccion = content.lower().count("redaccion")
            marca = ""
            if n_tecnicas > 0 or n_redaccion > 0:
                marca = f" (tecnicas={n_tecnicas}, redaccion={n_redaccion})"
            print(f"      {name}{marca}")
        except Exception:
            print(f"      {name}  [ERR]")
else:
    print(f"    [WARN] No existe {cmd_dir}")


# ══════════════════════════════════════════════════════════════════
# [5] Test client: fetch y contar filas
# ══════════════════════════════════════════════════════════════════
print(f"\n[5] Fetch real de /redaccion/tecnicas/")

from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()

u, _ = User.objects.get_or_create(
    username="test_tecnicas_diag",
    defaults={"is_active": True}
)
u.set_password("Test1234!")
u.save()

try:
    c = Client()
    c.login(username="test_tecnicas_diag", password="Test1234!")
    r = c.get("/redaccion/tecnicas/")
    print(f"    status: {r.status_code}")

    if r.status_code == 200:
        html = r.content.decode("utf-8", errors="replace")

        # Contar <tr> en la tabla de tecnicas
        # Buscar la tabla con el id/clase relevante
        if "No hay técnicas con esos filtros" in html:
            print(f"    [CONFIRMADO] La pagina dice 'No hay técnicas con esos filtros'")
        elif "No hay tecnicas" in html:
            print(f"    [CONFIRMADO] Sin tildes: 'No hay tecnicas'")

        # Contar filas de tabla
        rows = re.findall(r"<tr[^>]*>", html)
        print(f"    <tr> en el HTML: {len(rows)}")

        # Contar headers de tabla
        ths = re.findall(r"<th[^>]*>.*?</th>", html, re.DOTALL)
        print(f"    <th> en el HTML: {len(ths)}")

        # Info clave: contiene el numero esperado?
        for num in ["120", "100"]:
            if num in html:
                print(f"    Contiene '{num}': SI")

    # Probar con filtros
    print(f"\n    Variantes de URL:")
    variantes = [
        "/redaccion/tecnicas/",
        "/redaccion/tecnicas/?tipo=todos&nivel=todos",
        "/redaccion/tecnicas/?tipo=oracion",
        "/redaccion/tecnicas/?nivel=2",
        "/redaccion/tecnicas/?nivel=3",
    ]
    for url in variantes:
        try:
            r2 = c.get(url)
            html2 = r2.content.decode("utf-8", errors="replace")
            vacio = "No hay técnicas" in html2 or "No hay tecnicas" in html2
            print(f"    {'VACIO' if vacio else 'CON DATOS':<10} {url}  ({r2.status_code})")
        except Exception as e:
            print(f"    [ERR] {url}: {e}")
finally:
    u.delete()


# ══════════════════════════════════════════════════════════════════
# [6] VEREDICTO
# ══════════════════════════════════════════════════════════════════
print(f"\n[6] VEREDICTO")
print(f"    Revisa los bloques [1], [2], [3] para decidir la causa.")

print()
print("=" * 78)
print("*** FIN DEL DIAGNOSTICO ***")
print("=" * 78)
print()
print("Segun los hallazgos, los proximos pasos son:")
print("  - [1] dice 0 registros       -> falta correr seed_content (o seed_redaccion)")
print("  - [1] dice N>0 pero [5] vacio -> el view filtra mal")
print("  - [3] hay data files con 'redaccion'  -> correr el seed que los carga")
print("  - [4] hay comando 'seed_redaccion'    -> ejecutar ese comando")