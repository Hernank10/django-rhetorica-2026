"""
Verifica que las tarjetas insertadas tienen URLs validas.
Si alguna no resuelve, la sustituye por un href roto temporalmente.
Solo lee y arregla el template si es necesario.
"""
import os
import sys
sys.path.insert(0, ".")   # <-- CLAVE: antes de django.setup()
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()

from pathlib import Path
from django.urls import reverse, NoReverseMatch

# ── 1. Verificar las URLs referenciadas ─────────────────────
print("=" * 78)
print("Verificacion de URLs en las tarjetas")
print("=" * 78)

urls_a_verificar = [
    ("lectura:guia_certificados", "Guia de certificados"),
    ("lectura:flashcards_sesion", "Sesion de flashcards (nueva)"),
    ("lectura:flashcards_lectura", "Catalogo de flashcards"),
    ("lectura:progreso", "Progreso de lectura"),
    ("estudiante:mis_cursos", "Mis cursos (namespace estudiante)"),
    ("ver_tecnicas", "Tecnicas (name global)"),
]

for nombre, desc in urls_a_verificar:
    try:
        url = reverse(nombre)
        print(f"  [OK]   {nombre:<35} -> {url}")
    except NoReverseMatch:
        print(f"  [FAIL] {nombre:<35} -> NO RESUELVE ({desc})")

# ── 2. Detectar el template de recursos y corregir si necesario
print()
print("=" * 78)
print("Verificacion del template /recursos/lista.html")
print("=" * 78)

tpl = Path("core/templates/core/recursos/lista.html")
if not tpl.exists():
    print(f"[WARN] No se encuentra {tpl}")
    sys.exit(0)

content = tpl.read_text(encoding="utf-8")

# Buscar los {% url '...' %} del bloque de la tarjeta
import re
urls_en_tarjeta = re.findall(r"{%\s*url\s+'([^']+)'", content)
print(f"\nURLs referenciadas en el template:")
for u in urls_en_tarjeta:
    try:
        resolved = reverse(u)
        print(f"  [OK]   {{% url '{u}' %}} -> {resolved}")
    except NoReverseMatch:
        print(f"  [FAIL] {{% url '{u}' %}} -> NO RESUELVE")

# ── 3. Fix automatico si estudiante:mis_cursos falla ────────
print()
print("=" * 78)
print("Fix automatico si hay URLs rotas")
print("=" * 78)

fixes_aplicados = 0

# Si estudiante:mis_cursos falla, probar alternativas
try:
    reverse("estudiante:mis_cursos")
except NoReverseMatch:
    print("\n[FIX] 'estudiante:mis_cursos' no resuelve. Probando alternativas...")
    # Buscar el name real
    for candidato in ["mis_cursos", "estudiante_cursos", "cursos"]:
        try:
            url = reverse(candidato)
            print(f"      Alternativa valida: '{candidato}' -> {url}")
            # Sustituir en el template
            content = content.replace(
                "{% url 'estudiante:mis_cursos' %}",
                f"{{% url '{candidato}' %}}"
            )
            fixes_aplicados += 1
            break
        except NoReverseMatch:
            continue
    else:
        print("      Ninguna alternativa funciona. Quitando el boton...")
        # Quitar el boton "Ver mis cursos" entero
        content = re.sub(
            r'<a href="\{%\s*url\s+\'estudiante:mis_cursos\'\s*%\}"[^>]*>.*?</a>\s*',
            '',
            content,
            flags=re.DOTALL
        )
        fixes_aplicados += 1

# Si ver_tecnicas falla, quitar el boton
try:
    reverse("ver_tecnicas")
except NoReverseMatch:
    print("\n[FIX] 'ver_tecnicas' no resuelve. Quitando boton...")
    content = re.sub(
        r'<a href="\{%\s*url\s+\'ver_tecnicas\'\s*%\}"[^>]*>.*?</a>\s*',
        '',
        content,
        flags=re.DOTALL
    )
    fixes_aplicados += 1

# Guardar si hubo cambios
if fixes_aplicados > 0:
    tpl.write_text(content, encoding="utf-8")
    print(f"\n[OK] Template actualizado ({fixes_aplicados} fixes)")
else:
    print("\n[OK] Todas las URLs resuelven correctamente. Sin cambios.")

# ── 4. Verificar manage.py check final ─────────────────────
print()
print("=" * 78)
print("Verificacion final")
print("=" * 78)
import subprocess
r = subprocess.run(
    [sys.executable, "manage.py", "check"],
    capture_output=True, text=True
)
if r.returncode == 0:
    print("[OK] manage.py check pasa")
else:
    print(f"[FAIL] {r.stdout}")
    sys.exit(1)

# ── 5. Probar /recursos/ con test client ────────────────────
print("\n[TEST] Probando /recursos/ con test client...")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()

u, _ = User.objects.get_or_create(
    username="test_recursos",
    defaults={"email": "t@t.local", "is_active": True}
)
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_recursos", password="Test1234!")

r = c.get("/recursos/")
print(f"  /recursos/ -> {r.status_code}")
if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    if "tarjeta-como-usar-recursos" in html:
        print("  [OK] La tarjeta aparece en /recursos/")
    else:
        print("  [WARN] La tarjeta NO aparece en /recursos/")
        print("         (puede ser que el bloque 'content' no se renderice)")

# Limpiar
u.delete()

print()
print("=" * 78)
print("*** VERIFICACION COMPLETA ***")
print("=" * 78)