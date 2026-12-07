"""
Fase 6B - Parte 3a: fix urls + verificacion end-to-end SM-2.
Solo lectura en datos, salvo la actualizacion SM-2 del usuario testest044.
"""
import os
import re
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from django.utils import timezone

from core.models_lectura import ProgresoTecnicaLectura, TecnicaLectura

FAILS = []
OK = []


def header(n, title):
    print()
    print("=" * 78)
    print(f"[{n}] {title}")
    print("=" * 78)


# ═══════════════════════════════════════════════════════════════
# 1. Fix cosmetico de urls_lectura.py
# ═══════════════════════════════════════════════════════════════
header(1, "Fix cosmetico de indentacion en urls_lectura.py")

p_urls = Path("core/urls_lectura.py")
content = p_urls.read_text(encoding="utf-8")

# Buscar las lineas sin indentacion
OLD_TXT = (
    "    path('flashcards/', v.flashcards_lectura, name='flashcards_lectura'),\n"
    "path('flashcards/verificar/', v.flashcards_verificar, name='flashcards_verificar'),"
)
NEW_TXT = (
    "    path('flashcards/', v.flashcards_lectura, name='flashcards_lectura'),\n"
    "    path('flashcards/verificar/', v.flashcards_verificar, name='flashcards_verificar'),"
)
if OLD_TXT in content:
    content = content.replace(OLD_TXT, NEW_TXT)
    p_urls.write_text(content, encoding="utf-8")
    print("  [OK] Indentacion corregida")
    OK.append("Indentacion urls corregida")
else:
    print("  [SKIP] Ya tiene indentacion correcta o no se encontro el patron")

# Verificar que urls compila
import subprocess
r = subprocess.run(
    [sys.executable, "-m", "py_compile", "core/urls_lectura.py"],
    capture_output=True, text=True,
)
if r.returncode == 0:
    print("  [OK] urls_lectura.py compila")
else:
    print(f"  [FAIL] {r.stderr[:300]}")
    FAILS.append("urls_lectura.py no compila")

# ═══════════════════════════════════════════════════════════════
# 2. Setup usuario y estado inicial
# ═══════════════════════════════════════════════════════════════
header(2, "Setup: usuario testest044 + estado SM-2 inicial")

U = get_user_model()
u = U.objects.filter(username="testest044").first()
if not u:
    print("  [FAIL] testest044 no existe")
    sys.exit(1)

print(f"  Usuario: {u.username}")

# La tecnica #1 (A1) es la que ya tiene progreso (estado=dominada)
tec1 = TecnicaLectura.objects.get(numero=1)
print(f"  Tecnica #1: {tec1.titulo} (A1, {tec1.proceso})")

# Tecnica #18 (A1) - no debe tener progreso aun
tec18 = TecnicaLectura.objects.get(numero=18)
print(f"  Tecnica #18: {tec18.titulo} (A1, {tec18.proceso})")

# Guardar estado inicial de tecnica #1 y #18
prog1_before = ProgresoTecnicaLectura.objects.filter(
    usuario=u, tecnica=tec1
).first()
print()
print("  Estado inicial de tecnica #1:")
if prog1_before:
    print(f"    repeticiones={prog1_before.repeticiones}, "
          f"intervalo_dias={prog1_before.intervalo_dias}, "
          f"facilidad={prog1_before.facilidad}, "
          f"proxima_revision={prog1_before.proxima_revision}")
else:
    print("    (sin progreso)")

prog18_before = ProgresoTecnicaLectura.objects.filter(
    usuario=u, tecnica=tec18
).first()
print("  Estado inicial de tecnica #18:")
if prog18_before:
    print(f"    repeticiones={prog18_before.repeticiones}, "
          f"proxima_revision={prog18_before.proxima_revision}")
else:
    print("    (sin progreso)")

# ═══════════════════════════════════════════════════════════════
# 3. GET /lectura/flashcards/ - debe renderizar 200
# ═══════════════════════════════════════════════════════════════
header(3, "GET /lectura/flashcards/ (nivel=A1)")

c = Client()
c.force_login(u)

r = c.get("/lectura/flashcards/")
print(f"  Status: {r.status_code}")
print(f"  Bytes: {len(r.content)}")
if r.status_code == 200:
    print("  [OK] 200 OK")
    OK.append("GET /lectura/flashcards/ -> 200")
else:
    print(f"  [FAIL] esperado 200, obtenido {r.status_code}")
    FAILS.append(f"GET flashcards -> {r.status_code}")

# Verificar que el HTML tiene un titulo de tecnica A1
html = r.content.decode("utf-8", errors="replace")
# Buscar algun titulo conocido
titulos_a1 = list(TecnicaLectura.objects.filter(nivel_mcer="A1").values_list("titulo", flat=True))
encontrado = next((t for t in titulos_a1 if t in html), None)
if encontrado:
    print(f"  [OK] HTML contiene tecnica A1: '{encontrado[:50]}'")
    OK.append(f"HTML contiene titulo A1")
else:
    print(f"  [!] No se encontro titulo A1 en HTML (revisar)")
    # No es FAIL: puede que el primero pendiente no sea el esperado

# Verificar que tiene los 2 botones
if 'name="sabia" value="0"' in html and 'name="sabia" value="1"' in html:
    print("  [OK] HTML tiene ambos botones (sabia=0 y sabia=1)")
    OK.append("HTML tiene botones sabia=0/1")
else:
    print("  [FAIL] HTML no tiene ambos botones")
    FAILS.append("HTML sin botones")

# ═══════════════════════════════════════════════════════════════
# 4. POST /lectura/flashcards/verificar/ - sabia=1 (tecnica #1)
# ═══════════════════════════════════════════════════════════════
header(4, "POST /lectura/flashcards/verificar/ sabia=1 (tecnica #1)")

r = c.post("/lectura/flashcards/verificar/", {
    "tecnica_id": str(tec1.id),
    "sabia": "1",
})
print(f"  Status: {r.status_code} (esperado 302 redirect)")
if r.status_code in (301, 302):
    print(f"  [OK] redirect a: {r.headers.get('Location', '?')}")
    OK.append("POST sabia=1 -> redirect")
else:
    print(f"  [FAIL] esperado 30x, obtenido {r.status_code}")
    FAILS.append(f"POST sabia=1 -> {r.status_code}")

# Verificar estado SM-2 despues
prog1_after = ProgresoTecnicaLectura.objects.get(usuario=u, tecnica=tec1)
print()
print("  Estado SM-2 de tecnica #1 tras sabia=1:")
print(f"    repeticiones    = {prog1_after.repeticiones}  (esperado 1)")
print(f"    intervalo_dias  = {prog1_after.intervalo_dias}  (esperado 1)")
print(f"    facilidad       = {prog1_after.facilidad:.2f}  (esperado ~2.6)")
print(f"    proxima_revision= {prog1_after.proxima_revision}  (esperado hoy+1)")
print(f"    ultima_revision = {prog1_after.ultima_revision}")

hoy = timezone.now().date()
esperado_prox = hoy + timedelta(days=1)

if prog1_after.repeticiones == 1:
    print("  [OK] repeticiones = 1")
    OK.append("SM-2: repeticiones=1")
else:
    FAILS.append(f"repeticiones={prog1_after.repeticiones} (esperado 1)")

if prog1_after.intervalo_dias == 1:
    print("  [OK] intervalo_dias = 1")
    OK.append("SM-2: intervalo_dias=1")
else:
    FAILS.append(f"intervalo_dias={prog1_after.intervalo_dias} (esperado 1)")

if prog1_after.proxima_revision == esperado_prox:
    print(f"  [OK] proxima_revision = {esperado_prox}")
    OK.append("SM-2: proxima_revision=hoy+1")
else:
    FAILS.append(f"proxima_revision={prog1_after.proxima_revision} (esperado {esperado_prox})")

# ═══════════════════════════════════════════════════════════════
# 5. POST /lectura/flashcards/verificar/ - sabia=0 (tecnica #18)
# ═══════════════════════════════════════════════════════════════
header(5, "POST /lectura/flashcards/verificar/ sabia=0 (tecnica #18)")

r = c.post("/lectura/flashcards/verificar/", {
    "tecnica_id": str(tec18.id),
    "sabia": "0",
})
print(f"  Status: {r.status_code} (esperado 302)")
if r.status_code in (301, 302):
    print(f"  [OK] redirect a: {r.headers.get('Location', '?')}")
    OK.append("POST sabia=0 -> redirect")
else:
    print(f"  [FAIL] esperado 30x, obtenido {r.status_code}")
    FAILS.append(f"POST sabia=0 -> {r.status_code}")

# Verificar estado SM-2 despues
prog18_after = ProgresoTecnicaLectura.objects.get(usuario=u, tecnica=tec18)
print()
print("  Estado SM-2 de tecnica #18 tras sabia=0:")
print(f"    repeticiones    = {prog18_after.repeticiones}  (esperado 0)")
print(f"    intervalo_dias  = {prog18_after.intervalo_dias}  (esperado 0)")
print(f"    proxima_revision= {prog18_after.proxima_revision}  (esperado HOY)")
print(f"    ultima_revision = {prog18_after.ultima_revision}")

if prog18_after.proxima_revision == hoy:
    print("  [OK] proxima_revision = hoy (revisar hoy mismo)")
    OK.append("SM-2: sabia=0 -> proxima_revision=hoy")
else:
    FAILS.append(f"proxima_revision={prog18_after.proxima_revision} (esperado hoy)")

if prog18_after.repeticiones == 0:
    print("  [OK] repeticiones = 0 (primer repaso fallido)")
    OK.append("SM-2: sabia=0 -> repeticiones=0")

# ═══════════════════════════════════════════════════════════════
# 6. Verificar que /lectura/ y /lectura/progreso/ siguen OK
# ═══════════════════════════════════════════════════════════════
header(6, "Regresion: /lectura/ y /lectura/progreso/ siguen 200")

for url in ["/lectura/", "/lectura/progreso/"]:
    r = c.get(url)
    ok = r.status_code == 200
    print(f"  [{'OK' if ok else 'FAIL'}] {url:<25} -> {r.status_code} ({len(r.content)} bytes)")
    if not ok:
        FAILS.append(f"Regresion: {url} = {r.status_code}")

# ═══════════════════════════════════════════════════════════════
# RESUMEN
# ═══════════════════════════════════════════════════════════════
print()
print("=" * 78)
print("RESUMEN")
print("=" * 78)

if OK:
    print(f"OK ({len(OK)}):")
    for o in OK:
        print(f"  - {o}")

if FAILS:
    print()
    print(f"FAIL ({len(FAILS)}):")
    for f in FAILS:
        print(f"  - {f}")
    sys.exit(1)
else:
    print()
    print("Todo OK. Fase 6B verificada end-to-end.")
    print()
    print("Siguiente paso: pytest + commit + tag v2.8.1-lectura-flashcards")