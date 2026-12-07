"""
Diagnostico focalizado: construir 'Lectura asistida'.
- Ver el link exacto en index.html
- Ver las funciones de core/services/lectura.py
- Ver como se usa TTS en los templates existentes
- Ver la firma de la vista tts_servir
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

from django.urls import resolve

print("=" * 78)
print("DIAGNOSTICO: construir Lectura asistida")
print("=" * 78)

# ── 1. El link exacto en index.html ─────────────────────────
print("\n[1] Link 'Lectura asistida' en core/index.html:")
index = Path("core/templates/core/index.html")
if index.exists():
    txt = index.read_text(encoding="utf-8")
    # Buscar la linea que menciona "Lectura asistida"
    lines = txt.split("\n")
    for i, line in enumerate(lines, 1):
        if "asistida" in line.lower() or "lectura asist" in line.lower():
            print(f"  Linea {i}: {line.strip()}")
            # Mostrar contexto (2 lineas antes y 2 despues)
            start = max(0, i-3)
            end = min(len(lines), i+2)
            print(f"  Contexto:")
            for j in range(start, end):
                marker = ">>>" if j == i-1 else "   "
                print(f"    {marker} {lines[j].strip()[:100]}")

# ── 2. Funciones de core/services/lectura.py ────────────────
print("\n[2] Funciones en core/services/lectura.py:")
servicio = Path("core/services/lectura.py")
if servicio.exists():
    src = servicio.read_text(encoding="utf-8")
    print(f"  Tamano: {len(src)} bytes")
    for m in re.finditer(r"^def (\w+)\(([^)]*)\)", src, re.MULTILINE):
        print(f"  def {m.group(1)}({m.group(2)[:80]})")
    for m in re.finditer(r"^class (\w+)", src, re.MULTILINE):
        print(f"  class {m.group(1)}")
else:
    print(f"  [FAIL] No existe {servicio}")

# ── 3. Vista tts_servir ────────────────────────────────────
print("\n[3] Vista /tts/ (servir_audio):")
try:
    match = resolve("/tts/")
    print(f"  Vista: {match.func.__name__}")
    print(f"  Modulo: {match.func.__module__}")
    src = inspect.getsource(match.func)
    print(f"  Codigo:")
    for line in src.split("\n")[:25]:
        print(f"    {line}")
except Exception as e:
    print(f"  [FAIL] {e}")

# ── 4. Como se usa TTS en detalle_ejercicio.html ───────────
print("\n[4] TTS en core/detalle_ejercicio.html:")
detalle = Path("core/templates/core/detalle_ejercicio.html")
if detalle.exists():
    txt = detalle.read_text(encoding="utf-8")
    # Buscar <script> o fetch a /tts/
    for m in re.finditer(r'[^"\']*\/tts\/[^"\']*', txt):
        print(f"  Ref TTS: {m.group(0)[:120]}")
    # Buscar botones de audio
    for m in re.finditer(r'[^>]*audio[^<]*<', txt, re.IGNORECASE):
        print(f"  Audio: {m.group(0)[:100]}")
    # Ver si hay JS que hace click en palabras
    if "palabra" in txt.lower() or "word" in txt.lower():
        print(f"  [INFO] Menciona 'palabra'/'word' (click en palabras)")

# ── 5. Modelo Texto (campos disponibles) ───────────────────
print("\n[5] Modelo Texto (campos):")
try:
    from core.models_lectura import Texto
    for f in Texto._meta.fields:
        print(f"  {f.name:<20} {f.__class__.__name__}")
except Exception as e:
    print(f"  [FAIL] {e}")

# ── 6. Test POST /tts/ con texto de ejemplo ────────────────
print("\n[6] Test POST /tts/ con texto:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_tts", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_tts", password="Test1234!")

# Probar GET con parametro
try:
    r = c.get("/tts/", {"texto": "Hola mundo"})
    print(f"  GET /tts/?texto=Hola mundo -> {r.status_code}")
    if r.status_code == 200:
        print(f"  Content-Type: {r.get('Content-Type', 'n/a')}")
        print(f"  Content-Length: {len(r.content)} bytes")
except Exception as e:
    print(f"  GET falla: {e}")

# Probar POST
try:
    r = c.post("/tts/", {"texto": "Hola mundo"})
    print(f"  POST /tts/ (texto=Hola mundo) -> {r.status_code}")
except Exception as e:
    print(f"  POST falla: {e}")

u.delete()

print()
print("=" * 78)
print("*** DIAGNOSTICO COMPLETO ***")
print("=" * 78)