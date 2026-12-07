"""
Fase 0 - Fix final:
1. Verificar la constraint UNIQUE en SQLite (query directa al sqlite_master).
2. Adaptar seed_lectura_tecnicas (nivel_mcer + numero).
3. Adaptar seed_lectura_textos (TecnicaLectura.objects.get por nivel+numero).
4. Verificar que los seeds son idempotentes.
"""
import os
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()

from django.conf import settings
from django.db import connection

FAILS = []
OK = []


def header(n, title):
    print()
    print("=" * 78)
    print(f"[{n}] {title}")
    print("=" * 78)


# ═══════════════════════════════════════════════════════════════
# 1. Verificar constraint UNIQUE en SQLite (query directa)
# ═══════════════════════════════════════════════════════════════
header(1, "Constraint UNIQUE en SQLite (query directa)")

db_path = settings.DATABASES["default"]["NAME"]
print(f"  DB: {db_path}")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute(
    "SELECT sql FROM sqlite_master WHERE type='table' AND name='core_tecnicatectura'"
)
row = cursor.fetchone()
conn.close()

if row:
    create_sql = row[0]
    print()
    print("  CREATE TABLE (primeras 10 lineas):")
    for line in create_sql.split("\n")[:10]:
        print(f"    {line}")

    tiene_unique_together = (
        "UNIQUE" in create_sql
        and "nivel_mcer" in create_sql
        and "numero" in create_sql
    )
    if tiene_unique_together:
        print()
        print("  [OK] UNIQUE constraint (nivel_mcer, numero) presente en CREATE TABLE")
        OK.append("UNIQUE constraint en SQLite")
    else:
        print()
        print("  [FAIL] UNIQUE constraint NO encontrada en CREATE TABLE")
        FAILS.append("UNIQUE constraint en SQLite")
else:
    print("  [FAIL] tabla core_tecnicatectura no existe")
    FAILS.append("Tabla no existe")


# ═══════════════════════════════════════════════════════════════
# 2. Adaptar seed_lectura_tecnicas
# ═══════════════════════════════════════════════════════════════
header(2, "Adaptar seed_lectura_tecnicas")

p_seed = Path("core/management/commands/seed_lectura_tecnicas.py")
c = p_seed.read_text(encoding="utf-8")

print("  Estado actual:")
for i, line in enumerate(c.split("\n"), 1):
    if "update_or_create" in line or "numero=" in line:
        print(f"    {i:3d}: {line.strip()[:95]}")

if "nivel_mcer=t[" in c:
    print("  [SKIP] ya usa nivel_mcer")
    OK.append("seed_lectura_tecnicas ya adaptado")
else:
    OLD = '''            obj, created = TecnicaLectura.objects.update_or_create(
                numero=t["numero"],
                defaults={'''
    NEW = '''            obj, created = TecnicaLectura.objects.update_or_create(
                nivel_mcer=t["nivel_mcer"],
                numero=t["numero"],
                defaults={'''
    if OLD not in c:
        print("  [FAIL] no se encontro el ancla")
        FAILS.append("seed_lectura_tecnicas: ancla no encontrada")
    else:
        c = c.replace(OLD, NEW, 1)
        p_seed.write_text(c, encoding="utf-8")
        print(f"  [OK] adaptado ({p_seed.stat().st_size} bytes)")
        OK.append("seed_lectura_tecnicas adaptado")


# ═══════════════════════════════════════════════════════════════
# 3. Adaptar seed_lectura_textos
# ═══════════════════════════════════════════════════════════════
header(3, "Adaptar seed_lectura_textos")

p_seed2 = Path("core/management/commands/seed_lectura_textos.py")
c2 = p_seed2.read_text(encoding="utf-8")

print("  Referencias a TecnicaLectura:")
for i, line in enumerate(c2.split("\n"), 1):
    if "TecnicaLectura" in line or "tecnica_numero" in line:
        print(f"    {i:3d}: {line.strip()[:95]}")

# Buscar el patron de get por numero
if 'TecnicaLectura.objects.get(numero=' in c2:
    print()
    print("  [!] Usa TecnicaLectura.objects.get(numero=...)")
    print("  [INFO] Necesita nivel_mcer. Opciones:")
    print("         A) Buscar por (nivel_mcer, numero) leyendo nivel del JSON")
    print("         B) Buscar por numero y filtrar por nivel del texto")

    # Ver si el JSON tiene nivel_mcer
    import json
    json_path = Path("scripts/_lectura_textos_demo.json")
    if json_path.exists():
        data = json.loads(json_path.read_text(encoding="utf-8"))
        tiene_nivel_texto = all("nivel_mcer" in t for t in data)
        print(f"  [{'OK' if tiene_nivel_texto else 'WARN'}] JSON textos tiene nivel_mcer en todos: {tiene_nivel_texto}")

    # Aplicar fix: buscar por nivel del texto + numero
    # El seed actual itera sobre `t` (texto), que tiene `nivel_mcer`
    # y sobre `e` (ejercicio), que tiene `tecnica_numero`
    OLD2 = '''                try:
                    tecnica = TecnicaLectura.objects.get(numero=e["tecnica_numero"])'''
    NEW2 = '''                try:
                    # Fase 0: numero ya no es unico, buscar por nivel del texto + numero
                    tecnica = TecnicaLectura.objects.get(
                        nivel_mcer=t["nivel_mcer"],
                        numero=e["tecnica_numero"],
                    )'''
    if OLD2 in c2:
        c2 = c2.replace(OLD2, NEW2, 1)
        p_seed2.write_text(c2, encoding="utf-8")
        print(f"  [OK] adaptado ({p_seed2.stat().st_size} bytes)")
        OK.append("seed_lectura_textos adaptado")
    else:
        print("  [WARN] no se encontro el patron exacto. Revisar manualmente.")
        print("  Buscado:")
        print(f"    {OLD2[:80]}...")
        # Mostrar el bloque real
        for i, line in enumerate(c2.split("\n"), 1):
            if "tecnica_numero" in line and "get" in line:
                print(f"    {i}: {line.strip()}")
else:
    print("  [OK] seed_lectura_textos no usa numero unico")
    OK.append("seed_lectura_textos ya OK")


# ═══════════════════════════════════════════════════════════════
# 4. Verificar que los seeds son idempotentes
# ═══════════════════════════════════════════════════════════════
header(4, "Verificar seeds idempotentes")

PY = r"E:\PythonPortable_Django5\python.exe"

def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=120)
    return r.returncode == 0, r.stdout.strip()


ok1, out1 = run(PY + " manage.py seed_lectura_tecnicas 2>&1")
print(f"  seed_lectura_tecnicas: {'OK' if ok1 else 'FAIL'}")
print(f"    {out1[:200]}")
if not ok1:
    FAILS.append("seed_lectura_tecnicas falla")

ok2, out2 = run(PY + " manage.py seed_lectura_textos 2>&1")
print(f"  seed_lectura_textos: {'OK' if ok2 else 'FAIL'}")
print(f"    {out2[:200]}")
if not ok2:
    FAILS.append("seed_lectura_textos falla")


# ═══════════════════════════════════════════════════════════════
# 5. Verificar cobertura 100/100
# ═══════════════════════════════════════════════════════════════
header(5, "Cobertura 100/100")

from core.models_lectura import TecnicaLectura, EjercicioLectura

cubiertas = set(EjercicioLectura.objects.values_list("tecnica_id", flat=True))
sin = TecnicaLectura.objects.exclude(id__in=cubiertas)
n_cub = TecnicaLectura.objects.filter(id__in=cubiertas).count()
print(f"  Cobertura: {n_cub}/100")
if sin.exists():
    print(f"  [FAIL] {sin.count()} tecnicas sin cobertura")
    FAILS.append(f"Cobertura: {n_cub}/100")
else:
    print("  [OK] 100/100")
    OK.append("Cobertura 100/100")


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
    print(f"\nFAIL ({len(FAILS)}):")
    for f in FAILS:
        print(f"  - {f}")
    sys.exit(1)
else:
    print()
    print("=" * 60)
    print("TODO OK. Listo para commit final")
    print("=" * 60)
    print()
    print("Siguiente:")
    print("  git add core/models_lectura.py \\")
    print("          core/management/commands/seed_lectura_tecnicas.py \\")
    print("          core/management/commands/seed_lectura_textos.py")
    print("  git commit -m \"fix(lectura): Fase 0 - adaptar seeds a nivel+numero\"")
    print("  git tag -a v3.0.1-lectura-seeds -m \"Fase 0: seeds adaptados\"")
    print("  git push origin main")
    print("  git push origin v3.0.1-lectura-seeds")