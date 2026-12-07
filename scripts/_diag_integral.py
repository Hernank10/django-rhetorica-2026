"""
Diagnostico integral del modulo de Lectura (Fase 5, v2.7.0).

Verifica:
  1. DB: 100 tecnicas, 12 textos, 106 ejercicios, cobertura 100/100.
  2. JSON: coherencia con DB, numeros finales.
  3. Discrepancias de nivel MCER entre JSON y DB (A2:18 vs C1:16).
  4. Rutas: /lectura/, /lectura/progreso/, /lectura/1/ ... /lectura/12/.
  5. Template: hrefs de botones "Leer", href='#', 'lectura_selector'.
  6. Botones: cada boton "Leer" apunta a un /lectura/<id>/ valido.
  7. MCER: conteos por nivel (para el panel superior).
  8. Git: estado, ultimo commit, tags recientes.
  9. HTTP en produccion: status de las 7 URLs clave.
"""
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()

from core.models_lectura import (
    TecnicaLectura, Texto, EjercicioLectura,
    RespuestaLectura, ProgresoTecnicaLectura, ProgresoTexto,
)
from django.test import Client
from django.contrib.auth import get_user_model

FAILS = []
WARNS = []


def header(n, title):
    print()
    print("=" * 78)
    print(f"[{n}] {title}")
    print("=" * 78)


# ═══════════════════════════════════════════════════════════════
# 1. DB
# ═══════════════════════════════════════════════════════════════
header(1, "DB - conteos y cobertura (esperado 100/12/106)")

n_tec = TecnicaLectura.objects.count()
n_txt = Texto.objects.count()
n_ej = EjercicioLectura.objects.count()
n_resp = RespuestaLectura.objects.count()
n_ptl = ProgresoTecnicaLectura.objects.count()
n_ptx = ProgresoTexto.objects.count()

print(f"  TecnicaLectura:         {n_tec:>4}  (esperado 100)")
print(f"  Texto:                  {n_txt:>4}  (esperado 12)")
print(f"  EjercicioLectura:       {n_ej:>4}  (esperado 106)")
print(f"  RespuestaLectura:       {n_resp:>4}")
print(f"  ProgresoTecnicaLectura: {n_ptl:>4}")
print(f"  ProgresoTexto:          {n_ptx:>4}")

if n_tec != 100:
    FAILS.append(f"TecnicaLectura={n_tec} (esperado 100)")
if n_txt != 12:
    FAILS.append(f"Texto={n_txt} (esperado 12)")
if n_ej != 106:
    FAILS.append(f"EjercicioLectura={n_ej} (esperado 106)")

# Cobertura
print()
cubiertas_ids = set(EjercicioLectura.objects.values_list("tecnica_id", flat=True))
n_cub = TecnicaLectura.objects.filter(id__in=cubiertas_ids).count()
sin = TecnicaLectura.objects.exclude(id__in=cubiertas_ids).order_by("numero")
print(f"  Cobertura: {n_cub}/{n_tec}")
if sin:
    print(f"  [!] Sin cobertura ({sin.count()}):")
    for t in sin:
        print(f"      - {t.numero} [{t.proceso}/{t.nivel_mcer}] {t.titulo}")
    FAILS.append(f"Cobertura {n_cub}/{n_tec}")
else:
    print("  [OK] Cobertura completa")

# ═══════════════════════════════════════════════════════════════
# 2. JSON
# ═══════════════════════════════════════════════════════════════
header(2, "JSON - coherencia con DB")

json_tec_path = Path("scripts/_lectura_tecnicas_demo.json")
json_txt_path = Path("scripts/_lectura_textos_demo.json")

if not json_tec_path.exists():
    print(f"  [FAIL] {json_tec_path} NO EXISTE")
    FAILS.append("Falta JSON tecnicas")
    json_tec = []
else:
    json_tec = json.loads(json_tec_path.read_text(encoding="utf-8"))
    print(f"  [OK] {json_tec_path.name}: {len(json_tec)} items · {json_tec_path.stat().st_size} bytes")
    if len(json_tec) != n_tec:
        WARNS.append(f"JSON tecnicas ({len(json_tec)}) != DB ({n_tec})")

if not json_txt_path.exists():
    print(f"  [FAIL] {json_txt_path} NO EXISTE")
    FAILS.append("Falta JSON textos")
    json_txt = []
else:
    json_txt = json.loads(json_txt_path.read_text(encoding="utf-8"))
    print(f"  [OK] {json_txt_path.name}: {len(json_txt)} items · {json_txt_path.stat().st_size} bytes")
    if len(json_txt) != n_txt:
        WARNS.append(f"JSON textos ({len(json_txt)}) != DB ({n_txt})")

# Numeros finales
if json_tec:
    numeros = sorted(t["numero"] for t in json_tec)
    print(f"  Numeros: {numeros[0]}..{numeros[-1]} (total {len(numeros)})")
    if numeros != list(range(1, 101)):
        WARNS.append(f"Numeros no consecutivos: falta {set(range(1,101)) - set(numeros)}")

# ═══════════════════════════════════════════════════════════════
# 3. DISCREPANCIAS DE NIVEL MCER
# ═══════════════════════════════════════════════════════════════
header(3, "Discrepancias de nivel MCER (JSON vs DB)")

json_por_num = {t["numero"]: t for t in json_tec}
discrepancias = []
for t in TecnicaLectura.objects.order_by("numero"):
    j = json_por_num.get(t.numero)
    if j and j["nivel_mcer"] != t.nivel_mcer:
        discrepancias.append((t, j))

if discrepancias:
    print(f"  [!] {len(discrepancias)} discrepancia(s):")
    for t, j in discrepancias:
        print(f"      #{t.numero} {t.titulo[:50]}")
        print(f"          JSON: {j['nivel_mcer']}   DB: {t.nivel_mcer}")
    WARNS.append(f"{len(discrepancias)} tecnicas con nivel_mcer distinto entre JSON y DB")
else:
    print("  [OK] Sin discrepancias: JSON y DB coinciden")

# Distribucion MCER
print()
print("  Distribucion MCER (DB vs JSON):")
db_niv = Counter(t.nivel_mcer for t in TecnicaLectura.objects.all())
json_niv = Counter(t["nivel_mcer"] for t in json_tec)
for n in ["A1", "A2", "B1", "B2", "C1", "C2"]:
    db_n = db_niv.get(n, 0)
    js_n = json_niv.get(n, 0)
    marca = "  " if db_n == js_n else "  <-- DIFF"
    print(f"    {n}:  DB={db_n:>2}   JSON={js_n:>2}{marca}")

# Distribucion por proceso
print()
print("  Distribucion por proceso (DB):")
db_proc = Counter(t.proceso for t in TecnicaLectura.objects.all())
for p in ["P1", "P2", "P3", "P4"]:
    print(f"    {p}: {db_proc.get(p, 0)}")

# ═══════════════════════════════════════════════════════════════
# 4. RUTAS CON CLIENT
# ═══════════════════════════════════════════════════════════════
header(4, "Rutas con Client() (login testest044)")

U = get_user_model()
u = U.objects.filter(username="testest044").first()
if not u:
    print("  [!] testest044 no existe, usando testest001")
    u = U.objects.filter(username__startswith="testest").first()

if not u:
    print("  [FAIL] no hay usuarios testest*")
    FAILS.append("No hay usuarios testest*")
else:
    print(f"  Usuario: {u.username}")
    c = Client()
    c.force_login(u)

    urls = ["/lectura/", "/lectura/progreso/"]
    textos_orden = list(Texto.objects.order_by("orden"))
    for t in textos_orden:
        urls.append(f"/lectura/{t.id}/")

    for url in urls:
        try:
            r = c.get(url)
            ok = r.status_code == 200
            print(f"  {'[OK]' if ok else '[FAIL]'} {url:<20} -> {r.status_code} ({len(r.content)} bytes)")
            if not ok:
                FAILS.append(f"Ruta {url} = {r.status_code}")
        except Exception as e:
            print(f"  [FAIL] {url:<20} -> EXC: {type(e).__name__}: {str(e)[:100]}")
            FAILS.append(f"Ruta {url} EXC")

# ═══════════════════════════════════════════════════════════════
# 5. TEMPLATE Y BOTONES
# ═══════════════════════════════════════════════════════════════
header(5, "Template /lectura/ - hrefs, botones, residuos")

if u:
    c = Client()
    c.force_login(u)
    r = c.get("/lectura/")
    html = r.content.decode("utf-8", errors="replace")

    # 5a. Todos los href
    hrefs = re.findall(r'<a[^>]+href="([^"]*)"[^>]*>', html)
    lectura_hrefs = [h for h in hrefs if "lectura" in h.lower()]
    print(f"  [a href con 'lectura']: {len(lectura_hrefs)}")
    for h in sorted(set(lectura_hrefs))[:20]:
        print(f"    {h}")

    # 5b. Botones "Leer"
    patron = re.compile(
        r'<a[^>]+href="([^"]*)"[^>]*>([^<]*<i[^>]*></i>\s*(?:Leer|Repasar))',
        re.DOTALL,
    )
    botones = patron.findall(html)
    print()
    print(f"  Botones 'Leer'/'Repasar': {len(botones)}")
    for href, _ in botones:
        if not href.startswith("/lectura/"):
            FAILS.append(f"Boton con href invalido: {href!r}")
        print(f"    href={href!r}")

    # 5c. href='#'
    vacios = [h for h in hrefs if h in ("", "#")]
    print()
    print(f"  href='' o '#': {len(vacios)}")
    if len(vacios) > 15:
        WARNS.append(f"Muchos href vacios ({len(vacios)}): revisar navbar admin")

    # 5d. Residuos
    print()
    print(f"  'lectura_selector' en HTML: {'lectura_selector' in html}")
    print(f"  'NoReverseMatch' en HTML:   {'NoReverseMatch' in html}")
    if "lectura_selector" in html:
        FAILS.append("Residuo de lectura_selector en HTML")

# ═══════════════════════════════════════════════════════════════
# 6. GIT
# ═══════════════════════════════════════════════════════════════
header(6, "Git - branch, commits, tags, working tree")

import subprocess

def run(cmd, timeout=30):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        return r.returncode == 0, r.stdout.strip(), r.stderr.strip()
    except subprocess.TimeoutExpired:
        return False, "", "TIMEOUT"

ok, out, _ = run("git rev-parse --abbrev-ref HEAD")
print(f"  Branch: {out or '?'}")

ok, out, _ = run("git log --oneline -3")
print("  Ultimos 3 commits:")
for line in out.split("\n")[:3]:
    if line.strip():
        print(f"    {line.strip()}")

ok, out, _ = run("git tag --sort=-creatordate")
tags = [t for t in out.split("\n") if t.strip()]
print(f"  Tags recientes:")
for t in tags[:5]:
    print(f"    {t.strip()}")

ok, out, _ = run("git status --short")
if not out.strip():
    print("  [OK] Working tree limpio")
else:
    print(f"  [!] Cambios pendientes:")
    for line in out.split("\n")[:5]:
        if line.strip():
            print(f"    {line.strip()}")
    WARNS.append("Working tree no limpio")

# ═══════════════════════════════════════════════════════════════
# 7. HTTP EN PRODUCCION
# ═══════════════════════════════════════════════════════════════
header(7, "Produccion - status HTTP (Render)")

BASE = "https://django-rhetorica-2026-1.onrender.com"

try:
    import urllib.request
    import urllib.error

    def http_status(url, timeout=10):
        try:
            req = urllib.request.Request(url, method="HEAD")
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status
        except urllib.error.HTTPError as e:
            return e.code
        except Exception as e:
            return f"EXC: {type(e).__name__}"

    urls_prod = [
        "/",
        "/lectura/",
        "/lectura/progreso/",
        "/admin/",
    ]
    # Anadir los 12 textos
    for t in textos_orden:
        urls_prod.append(f"/lectura/{t.id}/")

    for path in urls_prod:
        status = http_status(BASE + path)
        ok = status == 200 or status == 302
        print(f"  {'[OK]' if ok else '[FAIL]'} {path:<25} -> {status}")
        if not ok and not isinstance(status, str):
            WARNS.append(f"Produccion {path} = {status}")

except Exception as e:
    print(f"  [WARN] No se pudo verificar produccion: {e}")
    WARNS.append(f"Verificacion produccion: {e}")

# ═══════════════════════════════════════════════════════════════
# 8. RESUMEN
# ═══════════════════════════════════════════════════════════════
print()
print("=" * 78)
print("RESUMEN")
print("=" * 78)
if FAILS:
    print(f"FAIL - {len(FAILS)} problema(s) CRITICO(S):")
    for f in FAILS:
        print(f"  - {f}")
else:
    print("OK - sin problemas criticos")

if WARNS:
    print()
    print(f"WARN - {len(WARNS)} aviso(s) (no bloqueantes):")
    for w in WARNS:
        print(f"  - {w}")

print()
print("=" * 78)
print("INTERPRETACION")
print("=" * 78)
print("""
  FAIL  -> hay un problema que rompe funcionalidad
  WARN  -> hay algo a revisar, pero no rompe

  Casos comunes:
    - Discrepancia A2/C1:  alguien cambio el nivel_mcer desde el admin.
                           Fix: corregir con shell + seed (update_or_create).
    - Botones 'Leer' con href invalido: template roto -> revisar indice.html.
    - Working tree no limpio: scripts temporales sin commitear (ignorados).
    - Produccion con 404: el deploy aun no termino o falta el commit.
""")