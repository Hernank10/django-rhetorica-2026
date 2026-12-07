"""
Diagnostico + ejecucion + fix de build.sh para Fase 3.

Pasos:
  1. Diagnostico local (JSON, DB, comandos, build.sh).
  2. Ejecuta seeds en local (verifica idempotencia).
  3. Anade el bloque de lectura a build.sh (con backup).
  4. Verifica que build.sh quedo bien.
  5. Imprime los comandos para el Shell de Render (hotfix).
  6. Imprime los comandos de git (commit + tag + push).

NO ejecuta git commit ni git push automaticamente.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()

from core.models_lectura import TecnicaLectura, Texto, EjercicioLectura

PY = r"E:\PythonPortable_Django5\python.exe"
FAILS = []
WARNS = []

# Bloque a anadir a build.sh
BLOQUE_BUILD = """

# Lectura (Fase 2 + Fase 3)
# Carga las 58 tecnicas lectoras y los 8 textos con sus ejercicios.
# Idempotente: no duplica en cada deploy.
if [ "$RUN_SEEDS" = "True" ]; then
  echo "Cargando tecnicas de lectura..."
  python manage.py seed_lectura_tecnicas || true
  echo "Cargando textos y ejercicios de lectura..."
  python manage.py seed_lectura_textos || true
fi
"""


def header(n, title):
    print()
    print("=" * 78)
    print(f"[{n}] {title}")
    print("=" * 78)


def run(cmd, timeout=120):
    try:
        r = subprocess.run(
            cmd, shell=True, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=timeout,
        )
        return r.returncode == 0, r.stdout.strip(), r.stderr.strip()
    except subprocess.TimeoutExpired:
        return False, "", f"TIMEOUT ({timeout}s)"


# ═══════════════════════════════════════════════════════════════
# 1. DIAGNOSTICO LOCAL
# ═══════════════════════════════════════════════════════════════
header(1, "DIAGNOSTICO LOCAL - JSON, DB, comandos, build.sh")

# 1a. JSON
print("  [JSON locales]")
for path, esperado in [
    ("scripts/_lectura_tecnicas_demo.json", 58),
    ("scripts/_lectura_textos_demo.json", 8),
]:
    p = Path(path)
    if not p.exists():
        print(f"    [FAIL] {path} NO EXISTE")
        FAILS.append(f"Falta {path}")
        continue
    data = json.loads(p.read_text(encoding="utf-8"))
    estado = "OK" if len(data) == esperado else "FAIL"
    print(f"    [{estado}] {path}: {len(data)} items · {p.stat().st_size} bytes")
    if len(data) != esperado:
        FAILS.append(f"{path}: {len(data)} != {esperado}")

# 1b. DB
print()
print("  [DB local]")
n_tec = TecnicaLectura.objects.count()
n_txt = Texto.objects.count()
n_ej = EjercicioLectura.objects.count()
print(f"    TecnicaLectura:   {n_tec:>4}  (esperado 58)")
print(f"    Texto:            {n_txt:>4}  (esperado 8)")
print(f"    EjercicioLectura: {n_ej:>4}  (esperado 61)")
if n_tec != 58: FAILS.append(f"TecnicaLectura local = {n_tec}")
if n_txt != 8: FAILS.append(f"Texto local = {n_txt}")
if n_ej != 61: FAILS.append(f"EjercicioLectura local = {n_ej}")

# 1c. Comandos
print()
print("  [Comandos de seed]")
for path, nombre in [
    ("core/management/commands/seed_lectura_tecnicas.py", "seed_lectura_tecnicas"),
    ("core/management/commands/seed_lectura_textos.py", "seed_lectura_textos"),
]:
    p = Path(path)
    if p.exists():
        print(f"    [OK] {nombre} ({p.stat().st_size} bytes)")
    else:
        print(f"    [FAIL] {nombre} NO EXISTE")
        FAILS.append(f"Falta {nombre}")

# 1d. build.sh (estado inicial)
print()
print("  [build.sh - estado inicial]")
p_build = Path("build.sh")
if not p_build.exists():
    print("    [FAIL] build.sh NO EXISTE")
    FAILS.append("Falta build.sh")
else:
    contenido = p_build.read_text(encoding="utf-8", errors="replace")
    tiene_tec = "seed_lectura_tecnicas" in contenido
    tiene_txt = "seed_lectura_textos" in contenido
    print(f"    [{'OK' if tiene_tec else 'FAIL'}] contiene 'seed_lectura_tecnicas'")
    print(f"    [{'OK' if tiene_txt else 'FAIL'}] contiene 'seed_lectura_textos'")
    if not tiene_tec:
        WARNS.append("build.sh no llama a seed_lectura_tecnicas (se va a anadir)")
    if not tiene_txt:
        WARNS.append("build.sh no llama a seed_lectura_textos (se va a anadir)")

# ═══════════════════════════════════════════════════════════════
# 2. EJECUTAR SEEDS EN LOCAL (idempotente)
# ═══════════════════════════════════════════════════════════════
header(2, "EJECUTAR SEEDS EN LOCAL (verifica idempotencia)")

print("  Comando: python manage.py seed_lectura_tecnicas")
ok, out, err = run(PY + " manage.py seed_lectura_tecnicas 2>&1")
print(f"    {'[OK]' if ok else '[FAIL]'} {out or err[:200]}")
if not ok:
    FAILS.append("seed_lectura_tecnicas local")

print()
print("  Comando: python manage.py seed_lectura_textos")
ok, out, err = run(PY + " manage.py seed_lectura_textos 2>&1")
print(f"    {'[OK]' if ok else '[FAIL]'} {out or err[:200]}")
if not ok:
    FAILS.append("seed_lectura_textos local")

# Verificar que no cambio nada (idempotente)
print()
print("  [Verificacion post-seed]")
n_tec2 = TecnicaLectura.objects.count()
n_txt2 = Texto.objects.count()
n_ej2 = EjercicioLectura.objects.count()
print(f"    TecnicaLectura:   {n_tec2:>4}  (debe seguir 58)")
print(f"    Texto:            {n_txt2:>4}  (debe seguir 8)")
print(f"    EjercicioLectura: {n_ej2:>4}  (debe seguir 61)")
if n_tec2 != 58 or n_txt2 != 8 or n_ej2 != 61:
    FAILS.append(f"Seed no idempotente: {n_tec2}/{n_txt2}/{n_ej2}")

# ═══════════════════════════════════════════════════════════════
# 3. AN ADIR BLOQUE A build.sh
# ═══════════════════════════════════════════════════════════════
header(3, "ANADIR BLOQUE A build.sh (con backup)")

if not p_build.exists():
    print("  [SKIP] build.sh no existe")
else:
    contenido = p_build.read_text(encoding="utf-8", errors="replace")

    if "seed_lectura_tecnicas" in contenido:
        print("  [SKIP] build.sh ya contiene los seeds de lectura")
    else:
        # Backup
        backup = Path("build.sh.bak")
        shutil.copy2(p_build, backup)
        print(f"  [OK] backup creado: {backup}")

        # Anadir bloque al final (con newline previo si no lo hay)
        if not contenido.endswith("\n"):
            contenido += "\n"
        contenido += BLOQUE_BUILD

        p_build.write_text(contenido, encoding="utf-8")
        print(f"  [OK] bloque anadido a build.sh ({p_build.stat().st_size} bytes)")

# ═══════════════════════════════════════════════════════════════
# 4. VERIFICAR build.sh
# ═══════════════════════════════════════════════════════════════
header(4, "VERIFICAR build.sh (debe contener los seeds)")

if p_build.exists():
    contenido = p_build.read_text(encoding="utf-8", errors="replace")
    tiene_tec = "seed_lectura_tecnicas" in contenido
    tiene_txt = "seed_lectura_textos" in contenido
    print(f"  [{'OK' if tiene_tec else 'FAIL'}] contiene 'seed_lectura_tecnicas'")
    print(f"  [{'OK' if tiene_txt else 'FAIL'}] contiene 'seed_lectura_textos'")
    if not (tiene_tec and tiene_txt):
        FAILS.append("build.sh no contiene los seeds tras el fix")

    print()
    print("  Ultimas 15 lineas de build.sh:")
    for line in contenido.split("\n")[-15:]:
        print(f"    {line}")

# ═══════════════════════════════════════════════════════════════
# 5. COMANDOS PARA EL SHELL DE RENDER (HOTFIX INMEDIATO)
# ═══════════════════════════════════════════════════════════════
header(5, "HOTFIX EN RENDER - comandos para el Shell")

print("""
  Abre Render -> tu servicio -> Shell y pega:

    python manage.py seed_lectura_tecnicas
    python manage.py seed_lectura_textos

  Output esperado:
    [OK] tecnicas: 0 creadas, 58 actualizadas (total: 58)
    [OK] textos: 0 creados, 8 actualizados | ejercicios: 0 creados, 61 actualizados

  (0 creadas / N actualizadas significa que el hotfix ya cargo los datos antes;
   N creadas / 0 actualizadas significa que este es el primer hotfix. Ambas OK.)

  Luego verifica en el navegador:

    https://django-rhetorica-2026-1.onrender.com/lectura/
    https://django-rhetorica-2026-1.onrender.com/lectura/7/
    https://django-rhetorica-2026-1.onrender.com/lectura/8/
    https://django-rhetorica-2026-1.onrender.com/admin/core/tecnicalectura/
    https://django-rhetorica-2026-1.onrender.com/admin/core/texto/
    https://django-rhetorica-2026-1.onrender.com/admin/core/ejerciciolectura/
""")

# ═══════════════════════════════════════════════════════════════
# 6. COMANDOS GIT (NO se ejecutan automaticamente)
# ═══════════════════════════════════════════════════════════════
header(6, "COMANDOS GIT - ejecutar manualmente")

print("""
  Copia y pega estos comandos cuando hayas verificado el hotfix en Render:

    git add build.sh
    git status --short

    git commit -m "fix(deploy): build.sh ejecuta seed_lectura_tecnicas y seed_lectura_textos (Fase 3)"
    git tag -a v2.5.2-deploy-fix -m "Fix: seeds de lectura en build.sh"

    git push origin main
    git push origin v2.5.2-deploy-fix

  Despues del push:

    1. Render detecta el push y redeploya (~5 min).
    2. En los Logs del deploy busca:
         "Cargando tecnicas de lectura..."
         "Cargando textos y ejercicios de lectura..."
    3. Verifica de nuevo las 6 URLs del paso [5].
""")

# ═══════════════════════════════════════════════════════════════
# RESUMEN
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
    print("OK - todo listo: JSON, DB, seeds y build.sh correctos")

if WARNS:
    print()
    print(f"WARN - {len(WARNS)} aviso(s):")
    for w in WARNS:
        print(f"  - {w}")

print()
print("=" * 78)
print("PLAN DE ACCION (en orden)")
print("=" * 78)
print("""
  1. [YA HECHO por este script] build.sh parcheado localmente.
  2. [AHORA] Render -> Shell -> ejecutar los 2 seeds (seccion [5]).
  3. [AHORA] Verificar las 6 URLs en el navegador.
  4. [DESPUES] Ejecutar los comandos git de la seccion [6].
  5. [DESPUES] Esperar redeploy y verificar logs + URLs.

  Si algo falla en el paso 2 o 3, NO ejecutes el paso 4.
""")