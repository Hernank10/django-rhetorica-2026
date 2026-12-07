"""
Fase 0 - Parte 2:
  1. Aplicar migracion 0028.
  2. Verificar renumeracion.
  3. Adaptar seed_lectura_tecnicas (update_or_create con nivel_mcer + numero).
  4. Adaptar seed_lectura_textos (TecnicaLectura.objects.get con nivel_mcer + numero).
  5. Adaptar seed_mcer_demo si usa TecnicaLectura.numero.
"""
import re
import subprocess
import sys
from pathlib import Path

PY = r"E:\PythonPortable_Django5\python.exe"
FAILS = []
OK = []


def run(cmd, timeout=120):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    return r.returncode == 0, r.stdout.strip(), r.stderr.strip()


def header(n, title):
    print()
    print("=" * 78)
    print(f"[{n}] {title}")
    print("=" * 78)


# ═══════════════════════════════════════════════════════════════
# 1. Aplicar migracion
# ═══════════════════════════════════════════════════════════════
header(1, "Aplicar migracion 0028_lectura_por_nivel")

ok, out, err = run(PY + " manage.py migrate core 2>&1")
print("  " + out.replace("\n", "\n  "))
if not ok:
    print(f"  [FAIL] {err[:500]}")
    sys.exit(1)
OK.append("Migracion 0028 aplicada")


# ═══════════════════════════════════════════════════════════════
# 2. Verificar renumeracion
# ═══════════════════════════════════════════════════════════════
header(2, "Verificar renumeracion por nivel")

import os
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()

from core.models_lectura import TecnicaLectura
from collections import Counter

print("  Tecnicas por nivel (despues de renumerar):")
for nivel in ["A1", "A2", "B1", "B2", "C1", "C2"]:
    nums = sorted(TecnicaLectura.objects.filter(
        nivel_mcer=nivel
    ).values_list("numero", flat=True))
    esperado = list(range(1, len(nums) + 1))
    ok_nivel = nums == esperado
    marca = "OK" if ok_nivel else "FAIL"
    print(f"    [{marca}] {nivel}: {len(nums)} tecnicas, numeros {nums[:3]}...{nums[-3:] if len(nums) > 3 else ''}")
    if not ok_nivel:
        print(f"           Esperado: {esperado[:5]}...")
        FAILS.append(f"{nivel}: numeros no son 1..{len(nums)}")

# Verificar unique_together
constraints = TecnicaLectura._meta.unique_together
print()
print(f"  unique_together: {constraints}")
if ("nivel_mcer", "numero") in constraints or constraints == (("nivel_mcer", "numero"),):
    print("  [OK] Constraint (nivel_mcer, numero) presente")
    OK.append("unique_together correcto")
else:
    FAILS.append(f"unique_together = {constraints}")


# ═══════════════════════════════════════════════════════════════
# 3. Adaptar seed_lectura_tecnicas
# ═══════════════════════════════════════════════════════════════
header(3, "Adaptar seed_lectura_tecnicas")

p_seed = Path("core/management/commands/seed_lectura_tecnicas.py")
c = p_seed.read_text(encoding="utf-8")

if "nivel_mcer=t[" in c:
    print("  [SKIP] seed ya usa nivel_mcer")
else:
    OLD = '''            obj, created = TecnicaLectura.objects.update_or_create(
                numero=t["numero"],
                defaults={'''
    NEW = '''            obj, created = TecnicaLectura.objects.update_or_create(
                nivel_mcer=t["nivel_mcer"],
                numero=t["numero"],
                defaults={'''
    if OLD not in c:
        print("  [FAIL] no se encontro el ancla en el seed")
        FAILS.append("seed: ancla no encontrada")
    else:
        c = c.replace(OLD, NEW, 1)
        p_seed.write_text(c, encoding="utf-8")
        print(f"  [OK] seed actualizado ({p_seed.stat().st_size} bytes)")
        OK.append("seed_lectura_tecnicas adaptado")


# ═══════════════════════════════════════════════════════════════
# 4. Adaptar seed_lectura_textos
# ═══════════════════════════════════════════════════════════════
header(4, "Adaptar seed_lectura_textos")

p_seed2 = Path("core/management/commands/seed_lectura_textos.py")
c2 = p_seed2.read_text(encoding="utf-8")

if 'TecnicaLectura.objects.get(\n                numero=' in c2 or 'TecnicaLectura.objects.get(numero=' in c2:
    print("  [!] Usa TecnicaLectura.objects.get(numero=...) → adaptar")
    # Buscar el patron
    for i, line in enumerate(c2.split("\n"), 1):
        if "TecnicaLectura" in line or "tecnica_numero" in line:
            print(f"    {i:3d}: {line.strip()[:95]}")
    print()
    print("  [INFO] Este seed necesita saber el nivel de cada tecnica.")
    print("         Opcion: pasar nivel_mcer en el JSON o buscarlo por numero unico.")
    print("         Como numero ya no es unico, hay que adaptar el JSON o el seed.")
    FAILS.append("seed_lectura_textos: usa numero unico (requiere decision manual)")
else:
    print("  [OK] seed_lectura_textos no usa numero unico de TecnicaLectura")


# ═══════════════════════════════════════════════════════════════
# 5. Adaptar seed_mcer_demo si aplica
# ═══════════════════════════════════════════════════════════════
header(5, "Verificar seed_mcer_demo")

p_seed3 = Path("core/management/commands/seed_mcer_demo.py")
if p_seed3.exists():
    c3 = p_seed3.read_text(encoding="utf-8")
    refs = [l for l in c3.split("\n") if "TecnicaLectura" in l]
    if refs:
        print(f"  [!] seed_mcer_demo referencia TecnicaLectura:")
        for l in refs[:5]:
            print(f"    {l.strip()[:95]}")
        print("  [INFO] Revisar si usa numero global o solo count()")
    else:
        print("  [OK] seed_mcer_demo no referencia TecnicaLectura")


# ═══════════════════════════════════════════════════════════════
# 6. Verificar que el seed sigue funcionando
# ═══════════════════════════════════════════════════════════════
header(6, "Verificar que el seed es idempotente (re-ejecutar)")

ok, out, err = run(PY + " manage.py seed_lectura_tecnicas 2>&1")
print(f"  {out[:200]}")
if ok:
    OK.append("seed re-ejecutable")
else:
    FAILS.append("seed falla tras adaptacion")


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
    print(f"\nFAIL/PENDIENTE ({len(FAILS)}):")
    for f in FAILS:
        print(f"  - {f}")
    print()
    print("  [BLOQUEADO] Resolver antes del commit.")
    sys.exit(1)
else:
    print()
    print("=" * 60)
    print("TODO OK. Listo para commit + tag v3.0.0")
    print("=" * 60)
    print()
    print("Siguiente:")
    print("  git add core/migrations/0028_lectura_por_nivel.py \\")
    print("          core/management/commands/seed_lectura_tecnicas.py")
    print("  git commit -m \"feat(lectura): Fase 0 - 100 tecnicas por nivel (migracion 0028)\"")
    print("  git tag -a v3.0.0-lectura-arquitectura -m \"Fase 0: arquitectura 600 tecnicas\"")
    print("  git push origin main")
    print("  git push origin v3.0.0-lectura-arquitectura")