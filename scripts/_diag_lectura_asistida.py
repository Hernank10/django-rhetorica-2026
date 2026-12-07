"""
Diagnostico: encontrar la URL y el template de 'Lectura asistida'.
Verifica si la vista responde, si el template existe, y si renderiza.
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

from django.urls import get_resolver, URLPattern, URLResolver, resolve, reverse, NoReverseMatch

print("=" * 78)
print("DIAGNOSTICO: Lectura asistida")
print("=" * 78)

# ── 1. Buscar URLs con 'asist' o 'lectura' ──────────────────
resolver = get_resolver()

def walk(patterns, prefix=""):
    rows = []
    for p in patterns:
        if isinstance(p, URLPattern):
            full = prefix + str(p.pattern)
            if p.name:
                rows.append((full, p.name, p.callback))
        elif isinstance(p, URLResolver):
            ns = p.namespace or ""
            new_prefix = prefix + str(p.pattern) + (f"[{ns}]/" if ns else "")
            rows.extend(walk(p.url_patterns, new_prefix))
    return rows

rows = walk(resolver.url_patterns)

print("\n[1] URLs con 'asist' en path o name:")
for full, name, cb in rows:
    if "asist" in full.lower() or "asist" in name.lower():
        print(f"  {full:<55} name={name:<25} cb={cb.__name__}")

print("\n[2] URLs de lectura:")
for full, name, cb in rows:
    if "lectura" in full.lower() and "admin" not in full.lower():
        print(f"  {full:<55} name={name:<25} cb={cb.__name__}")

# ── 2. Buscar 'Lectura asistida' en templates ──────────────
print("\n[3] Templates con 'asistida' o 'TTS' o 'tts':")
for html in Path("core/templates").rglob("*.html"):
    try:
        txt = html.read_text(encoding="utf-8", errors="replace")
        if "asistida" in txt.lower() or "TTS" in txt:
            print(f"  {html}")
    except Exception:
        pass

# ── 3. Buscar 'Lectura asistida' en el menú / base.html ────
print("\n[4] Referencias a 'Lectura asistida' en templates:")
for html in Path("core/templates").rglob("*.html"):
    try:
        txt = html.read_text(encoding="utf-8", errors="replace")
        if "Lectura asistida" in txt:
            print(f"  {html}")
            # Buscar el href
            for m in re.finditer(r'href=["\']([^"\']+)["\'][^>]*>[^<]*Lectura asistida', txt):
                print(f"    href -> {m.group(1)}")
            for m in re.finditer(r'Lectura asistida[^<]*</a>', txt):
                print(f"    contexto: {m.group(0)[:100]}")
    except Exception:
        pass

# ── 4. Buscar 'asistida' en views ───────────────────────────
print("\n[5] Referencias a 'asistida' en .py:")
for py in Path("core").rglob("*.py"):
    if "migrations" in str(py):
        continue
    try:
        txt = py.read_text(encoding="utf-8", errors="replace")
        if "asistida" in txt.lower():
            print(f"  {py}")
            for m in re.finditer(r'def (\w*asist\w*)\(', txt, re.IGNORECASE):
                print(f"    def {m.group(1)}")
            for m in re.finditer(r'["\']([^"\']*asist[^"\']*\.html)["\']', txt, re.IGNORECASE):
                print(f"    template -> {m.group(1)}")
    except Exception:
        pass

# ── 5. Intentar resolver posibles URLs ─────────────────────
print("\n[6] Intentando resolver URLs candidatas:")
candidatas = [
    "/lectura/asistida/",
    "/lectura-asistida/",
    "/lectura/asistencia/",
    "/asistida/",
    "/asistencia/",
    "/lectura/tts/",
    "/tts/",
]
for url in candidatas:
    try:
        m = resolve(url)
        print(f"  [OK]   {url} -> view={m.func.__name__}, name={m.url_name}")
    except Exception:
        pass

# ── 6. Intentar reverse de names candidatos ─────────────────
print("\n[7] Intentando reverse de names candidatos:")
for name in ["lectura_asistida", "asistida", "asistencia", "lectura_tts", "tts",
             "lectura:asistida", "lectura:lectura_asistida", "lectura:tts"]:
    try:
        url = reverse(name)
        print(f"  [OK]   {name:<30} -> {url}")
    except NoReverseMatch:
        pass

# ── 7. Test client GET a posibles URLs ──────────────────────
print("\n[8] Test client GET a posibles URLs:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_asistida", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_asistida", password="Test1234!")

for url in candidatas:
    try:
        r = c.get(url)
        print(f"  {url:<30} -> {r.status_code}")
    except Exception as e:
        print(f"  {url:<30} -> EXC {e}")

u.delete()

print()
print("=" * 78)
print("*** DIAGNOSTICO COMPLETO ***")
print("=" * 78)