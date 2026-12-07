"""
Diagnostico pre-Fase 6 (flashcards).

Verifica:
  1. DB: 100 tecnicas, 12 textos, 106 ejercicios, cobertura 100/100.
  2. Documentacion: CHANGELOG v2.7.0, DEPLOY leccion, ANALYTICS modulo.
  3. Flashcards existentes: buscar modelos, vistas, templates, urls.
  4. Directorio A1 Castellano: buscar si existe y que contiene.
  5. Modelos en core: listar todos los modelos.
  6. Rutas: /lectura/, /flashcards/ (si existe).
  7. Git: estado, ultimo commit, tags.
  8. Produccion: status HTTP.
"""
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()

from core.models_lectura import TecnicaLectura, Texto, EjercicioLectura
from django.test import Client
from django.contrib.auth import get_user_model

FAILS = []
WARNS = []
INFO = []


def header(n, title):
    print()
    print("=" * 78)
    print(f"[{n}] {title}")
    print("=" * 78)


# ═══════════════════════════════════════════════════════════════
# 1. DB
# ═══════════════════════════════════════════════════════════════
header(1, "DB - conteos y cobertura")

n_tec = TecnicaLectura.objects.count()
n_txt = Texto.objects.count()
n_ej = EjercicioLectura.objects.count()

print(f"  TecnicaLectura:   {n_tec:>4}  (esperado 100)")
print(f"  Texto:            {n_txt:>4}  (esperado 12)")
print(f"  EjercicioLectura: {n_ej:>4}  (esperado 106)")

if n_tec != 100: FAILS.append(f"TecnicaLectura={n_tec}")
if n_txt != 12: FAILS.append(f"Texto={n_txt}")
if n_ej != 106: FAILS.append(f"EjercicioLectura={n_ej}")

cubiertas_ids = set(EjercicioLectura.objects.values_list("tecnica_id", flat=True))
n_cub = TecnicaLectura.objects.filter(id__in=cubiertas_ids).count()
print()
print(f"  Cobertura: {n_cub}/{n_tec}")
if n_cub == n_tec:
    print("  [OK] Cobertura completa 100/100")
else:
    FAILS.append(f"Cobertura {n_cub}/{n_tec}")

# ═══════════════════════════════════════════════════════════════
# 2. DOCUMENTACION
# ═══════════════════════════════════════════════════════════════
header(2, "Documentacion - CHANGELOG, DEPLOY, ANALYTICS")

p_changelog = Path("CHANGELOG.md")
if p_changelog.exists():
    c = p_changelog.read_text(encoding="utf-8")
    tiene_v270 = "## [v2.7.0]" in c
    tiene_v252 = "## [v2.5.2]" in c
    tiene_v240 = "## [v2.4.0]" in c
    print(f"  [{'OK' if tiene_v270 else 'FAIL'}] CHANGELOG tiene v2.7.0")
    print(f"  [{'OK' if tiene_v252 else 'FAIL'}] CHANGELOG tiene v2.5.2")
    print(f"  [{'OK' if tiene_v240 else 'FAIL'}] CHANGELOG tiene v2.4.0")
    print(f"  Tamano: {p_changelog.stat().st_size} bytes")
    if not (tiene_v270 and tiene_v252 and tiene_v240):
        WARNS.append("CHANGELOG incompleto")
else:
    print("  [FAIL] CHANGELOG.md no existe")
    FAILS.append("Falta CHANGELOG.md")

p_deploy = Path("docs/DEPLOY.md")
if p_deploy.exists():
    c = p_deploy.read_text(encoding="utf-8")
    tiene_leccion = "Leccion aprendida" in c
    tiene_seed = "seed_lectura_tecnicas" in c
    print(f"  [{'OK' if tiene_leccion else 'FAIL'}] DEPLOY tiene 'Leccion aprendida'")
    print(f"  [{'OK' if tiene_seed else 'FAIL'}] DEPLOY menciona 'seed_lectura_tecnicas'")
    print(f"  Tamano: {p_deploy.stat().st_size} bytes")
    if not (tiene_leccion and tiene_seed):
        WARNS.append("DEPLOY incompleto")
else:
    print("  [FAIL] docs/DEPLOY.md no existe")
    FAILS.append("Falta docs/DEPLOY.md")

p_analytics = Path("docs/ANALYTICS.md")
if p_analytics.exists():
    c = p_analytics.read_text(encoding="utf-8")
    tiene_modulo = "Modulo de lectura" in c or "models_lectura" in c
    print(f"  [{'OK' if tiene_modulo else 'FAIL'}] ANALYTICS tiene 'Modulo de lectura'")
    print(f"  Tamano: {p_analytics.stat().st_size} bytes")
    if not tiene_modulo:
        WARNS.append("ANALYTICS sin modulo lectura")
else:
    print("  [FAIL] docs/ANALYTICS.md no existe")
    FAILS.append("Falta docs/ANALYTICS.md")

# ═══════════════════════════════════════════════════════════════
# 3. FLASHCARDS EXISTENTES
# ═══════════════════════════════════════════════════════════════
header(3, "Flashcards existentes - buscar en el proyecto")

# 3a. Archivos con "flashcard" en el nombre
patrones = [
    "**/models_flashcard*.py",
    "**/views_flashcard*.py",
    "**/urls_flashcard*.py",
    "**/admin_flashcard*.py",
    "**/*flashcard*.html",
    "**/*tarjeta*.html",
    "**/*flashcard*.py",
]
encontrados = []
for p in patrones:
    for f in Path(".").glob(p):
        if "venv" not in str(f) and ".git" not in str(f):
            encontrados.append(f)
if encontrados:
    print(f"  [!] Archivos con 'flashcard' en el nombre ({len(encontrados)}):")
    for f in encontrados[:10]:
        print(f"    {f}")
    INFO.append(f"Existen {len(encontrados)} archivos flashcard")
else:
    print("  [OK] Ningun archivo con 'flashcard' en el nombre")

# 3b. Buscar 'flashcard' o 'tarjeta' en codigo Python
print()
print("  Buscando 'flashcard' o 'tarjeta' en codigo Python...")
encontrados_texto = []
for py_file in Path("core").rglob("*.py"):
    if "migrations" in str(py_file):
        continue
    try:
        c = py_file.read_text(encoding="utf-8", errors="ignore")
        if "flashcard" in c.lower() or "tarjeta" in c.lower():
            encontrados_texto.append(py_file)
    except Exception:
        continue
if encontrados_texto:
    print(f"  [!] Archivos con 'flashcard'/'tarjeta' en el contenido ({len(encontrados_texto)}):")
    for f in encontrados_texto[:10]:
        print(f"    {f}")
    INFO.append(f"Contenido flashcard/tarjeta en {len(encontrados_texto)} archivos")
else:
    print("  [OK] Sin 'flashcard'/'tarjeta' en el contenido de core/")

# 3c. Buscar 'flashcard' en templates
print()
print("  Buscando 'flashcard' en templates HTML...")
encontrados_html = []
for html_file in Path("core/templates").rglob("*.html"):
    try:
        c = html_file.read_text(encoding="utf-8", errors="ignore")
        if "flashcard" in c.lower():
            encontrados_html.append(html_file)
    except Exception:
        continue
if encontrados_html:
    print(f"  [!] Templates con 'flashcard' ({len(encontrados_html)}):")
    for f in encontrados_html[:10]:
        print(f"    {f}")
    INFO.append(f"{len(encontrados_html)} templates flashcard")
else:
    print("  [OK] Sin 'flashcard' en templates")

# 3d. Buscar 'flashcard' en urls
print()
print("  Buscando 'flashcard' en urls...")
urls_encontradas = []
for urls_file in Path(".").rglob("urls*.py"):
    if "venv" in str(urls_file) or ".git" in str(urls_file):
        continue
    try:
        c = urls_file.read_text(encoding="utf-8", errors="ignore")
        if "flashcard" in c.lower():
            urls_encontradas.append(urls_file)
    except Exception:
        continue
if urls_encontradas:
    print(f"  [!] URLs con 'flashcard' ({len(urls_encontradas)}):")
    for f in urls_encontradas:
        print(f"    {f}")
    INFO.append(f"URLs flashcard en {len(urls_encontradas)} archivos")
else:
    print("  [OK] Sin 'flashcard' en URLs")

# ═══════════════════════════════════════════════════════════════
# 4. DIRECTORIO A1 CASTELLANO
# ═══════════════════════════════════════════════════════════════
header(4, "Directorio ejercicios_completos-lengua-castellana/")

p_a1 = Path("ejercicios_completos-lengua-castellana")
if p_a1.exists():
    print(f"  [OK] Existe: {p_a1}")
    print(f"  Contiene:")
    try:
        for f in sorted(p_a1.iterdir())[:20]:
            tipo = "DIR" if f.is_dir() else "FILE"
            size = "" if f.is_dir() else f" ({f.stat().st_size} bytes)"
            print(f"    [{tipo}] {f.name}{size}")
        n_items = len(list(p_a1.iterdir()))
        if n_items > 20:
            print(f"    ... y {n_items - 20} mas")
    except Exception as e:
        print(f"  [WARN] No se pudo leer: {e}")

    # Buscar flashcards dentro
    print()
    print("  Buscando 'flashcard' dentro del directorio...")
    encontrados_a1 = []
    for f in p_a1.rglob("*"):
        if f.is_file() and "flashcard" in f.name.lower():
            encontrados_a1.append(f)
    if encontrados_a1:
        print(f"  [!] Archivos flashcard en A1 Castellano ({len(encontrados_a1)}):")
        for f in encontrados_a1[:15]:
            print(f"    {f}")
        INFO.append(f"A1 Castellano tiene {len(encontrados_a1)} archivos flashcard")
    else:
        print("  [INFO] Sin archivos con 'flashcard' en el nombre")
        # Buscar contenido
        contenidos = []
        for f in p_a1.rglob("*"):
            if f.is_file() and f.suffix in (".html", ".py", ".json", ".md"):
                try:
                    c = f.read_text(encoding="utf-8", errors="ignore")
                    if "flashcard" in c.lower():
                        contenidos.append(f)
                except Exception:
                    continue
        if contenidos:
            print(f"  [!] Archivos con 'flashcard' en contenido ({len(contenidos)}):")
            for f in contenidos[:10]:
                print(f"    {f}")
            INFO.append(f"A1 Castellano con 'flashcard' en contenido: {len(contenidos)} archivos")
else:
    print(f"  [INFO] No existe {p_a1} en este directorio")
    print("  (Si las flashcards estan en otro repo, no son visibles desde aqui)")

# ═══════════════════════════════════════════════════════════════
# 5. MODELOS EN CORE
# ═══════════════════════════════════════════════════════════════
header(5, "Modelos en core/models*.py")

for f in sorted(Path("core").glob("models*.py")):
    try:
        c = f.read_text(encoding="utf-8")
        n_clases = c.count("\nclass ")
        print(f"  {f.name:<30}  {n_clases:>2} clases")
    except Exception:
        continue

# ═══════════════════════════════════════════════════════════════
# 6. RUTAS
# ═══════════════════════════════════════════════════════════════
header(6, "Rutas - /lectura/ y /flashcards/ (si existe)")

U = get_user_model()
u = U.objects.filter(username="testest044").first()
if not u:
    u = U.objects.filter(username__startswith="testest").first()

if u:
    print(f"  Usuario: {u.username}")
    c = Client()
    c.force_login(u)

    rutas = ["/lectura/", "/lectura/progreso/"]
    primer_texto = Texto.objects.order_by("orden").first()
    if primer_texto:
        rutas.append(f"/lectura/{primer_texto.id}/")

    # Anadir flashcards si existen en urls
    for urls_file in Path(".").rglob("urls*.py"):
        try:
            cu = urls_file.read_text(encoding="utf-8", errors="ignore")
            if "flashcard" in cu.lower():
                for path_match in re.findall(r"path\(['\"]([^'\"]*flashcard[^'\"]*)['\"]", cu, re.IGNORECASE):
                    rutas.append("/" + path_match.lstrip("/"))
        except Exception:
            continue

    for url in rutas:
        try:
            r = c.get(url)
            ok = r.status_code in (200, 302)
            print(f"  {'[OK]' if ok else '[FAIL]'} {url:<35} -> {r.status_code}")
        except Exception as e:
            print(f"  [FAIL] {url:<35} -> EXC: {type(e).__name__}")

# ═══════════════════════════════════════════════════════════════
# 7. GIT
# ═══════════════════════════════════════════════════════════════
header(7, "Git - estado")

import subprocess


def run(cmd, timeout=30):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        return r.returncode == 0, r.stdout.strip()
    except Exception:
        return False, ""


_, out = run("git rev-parse --abbrev-ref HEAD")
print(f"  Branch: {out}")

_, out = run("git log --oneline -3")
print("  Ultimos 3 commits:")
for line in out.split("\n")[:3]:
    if line.strip():
        print(f"    {line.strip()}")

_, out = run("git tag --sort=-creatordate")
tags = [t for t in out.split("\n") if t.strip()]
print(f"  Tags recientes:")
for t in tags[:5]:
    print(f"    {t.strip()}")

_, out = run("git status --short")
if not out.strip():
    print("  [OK] Working tree limpio")
else:
    print(f"  [!] Cambios pendientes:")
    for line in out.split("\n")[:5]:
        if line.strip():
            print(f"    {line.strip()}")
    WARNS.append("Working tree no limpio")

# ═══════════════════════════════════════════════════════════════
# 8. PRODUCCION
# ═══════════════════════════════════════════════════════════════
header(8, "Produccion - status HTTP")

BASE = "https://django-rhetorica-2026-1.onrender.com"

try:
    import urllib.request
    import urllib.error

    def http_status(url, timeout=8):
        try:
            req = urllib.request.Request(url, method="HEAD")
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status
        except urllib.error.HTTPError as e:
            return e.code
        except Exception as e:
            return f"EXC: {type(e).__name__}"

    for path in ["/", "/lectura/", "/lectura/progreso/", "/admin/"]:
        status = http_status(BASE + path)
        ok = status == 200 or status == 302
        print(f"  {'[OK]' if ok else '[FAIL]'} {path:<25} -> {status}")
        if not ok:
            WARNS.append(f"Produccion {path} = {status}")
except Exception as e:
    print(f"  [WARN] No se pudo verificar: {e}")

# ═══════════════════════════════════════════════════════════════
# 9. RESUMEN
# ═══════════════════════════════════════════════════════════════
print()
print("=" * 78)
print("RESUMEN")
print("=" * 78)

if FAILS:
    print(f"FAIL - {len(FAILS)} problema(s):")
    for f in FAILS:
        print(f"  - {f}")
else:
    print("OK - sin problemas criticos")

if WARNS:
    print()
    print(f"WARN - {len(WARNS)} aviso(s):")
    for w in WARNS:
        print(f"  - {w}")

if INFO:
    print()
    print(f"INFO - {len(INFO)} hallazgo(s):")
    for i in INFO:
        print(f"  - {i}")

print()
print("=" * 78)
print("INTERPRETACION")
print("=" * 78)
print("""
  FAIL  -> hay un problema que rompe funcionalidad
  WARN  -> algo a revisar, pero no bloquea
  INFO  -> hallazgo informativo (no es problema)

  Para la Fase 6 (flashcards):
    - Si [3] y [4] NO encuentran archivos flashcard:
        -> Empezamos desde cero. No hay codigo previo que reutilizar.
    - Si [4] encuentra archivos flashcard en A1 Castellano:
        -> Revisar esos archivos antes de disenar la Fase 6.
           Puede que haya modelos/vistas reutilizables.

  Siguiente paso: confirmar las 4 decisiones del diseno
  (Opción A/B, MVP A1, sí/no o Anki, y si A1 Castellano existe).
""")