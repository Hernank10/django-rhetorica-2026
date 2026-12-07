"""
Recuperacion total:
1. Borrar TODOS los datos de lectura (respuestas, progreso, ejercicios, tecnicas).
2. Renumerar el JSON de tecnicas (numero global → numero por nivel).
3. Actualizar el JSON de textos (añadir tecnica_nivel + renumerar).
4. Re-sembrar con los seeds adaptados.
5. Verificar cobertura 100/100.
"""
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()

from core.models_lectura import (
    TecnicaLectura, EjercicioLectura, RespuestaLectura, ProgresoTecnicaLectura,
)

OK = []
FAILS = []


def header(n, title):
    print()
    print("=" * 78)
    print(f"[{n}] {title}")
    print("=" * 78)


# ═══════════════════════════════════════════════════════════════
# 1. Borrar todo
# ═══════════════════════════════════════════════════════════════
header(1, "Limpiar DB (respuestas → progreso → ejercicios → tecnicas)")

n_resp = RespuestaLectura.objects.count()
n_prog = ProgresoTecnicaLectura.objects.count()
n_ej = EjercicioLectura.objects.count()
n_tec = TecnicaLectura.objects.count()

print(f"  Antes: resp={n_resp}, prog={n_prog}, ej={n_ej}, tec={n_tec}")

RespuestaLectura.objects.all().delete()
print(f"  [OK] RespuestaLectura borrados ({n_resp})")
ProgresoTecnicaLectura.objects.all().delete()
print(f"  [OK] ProgresoTecnicaLectura borrados ({n_prog})")
EjercicioLectura.objects.all().delete()
print(f"  [OK] EjercicioLectura borrados ({n_ej})")
TecnicaLectura.objects.all().delete()
print(f"  [OK] TecnicaLectura borradas ({n_tec})")

print(f"  Despues: tec={TecnicaLectura.objects.count()}, ej={EjercicioLectura.objects.count()}")
OK.append("DB limpiada")


# ═══════════════════════════════════════════════════════════════
# 2. Renumerar el JSON de tecnicas
# ═══════════════════════════════════════════════════════════════
header(2, "Renumerar JSON de tecnicas (numero global → numero por nivel)")

json_tec_path = Path("scripts/_lectura_tecnicas_demo.json")
tecnicas = json.loads(json_tec_path.read_text(encoding="utf-8"))

# Ordenar por nivel y numero global
tecnicas_por_nivel = defaultdict(list)
for t in tecnicas:
    tecnicas_por_nivel[t["nivel_mcer"]].append(t)

# Asignar nuevo numero por nivel + guardar numero_global
mapeo = {}  # numero_global → (nivel, numero_nuevo)
tecnicas_renumeradas = []
for nivel in ["A1", "A2", "B1", "B2", "C1", "C2"]:
    tecs = sorted(tecnicas_por_nivel[nivel], key=lambda x: x["numero"])
    for i, t in enumerate(tecs, start=1):
        numero_global = t["numero"]
        mapeo[numero_global] = (nivel, i)
        t_nueva = dict(t)
        t_nueva["numero_global"] = numero_global
        t_nueva["numero"] = i
        tecnicas_renumeradas.append(t_nueva)

# Guardar JSON renumerado
json_tec_path.write_text(
    json.dumps(tecnicas_renumeradas, ensure_ascii=False, indent=2),
    encoding="utf-8",
)
print(f"  [OK] {json_tec_path.name} renumerado ({len(tecnicas_renumeradas)} tecnicas)")
print(f"  Primeros 5:")
for t in tecnicas_renumeradas[:5]:
    print(f"    {t['nivel_mcer']}#{t['numero']} (era #{t['numero_global']}) - {t['titulo'][:50]}")
OK.append("JSON tecnicas renumerado")


# ═══════════════════════════════════════════════════════════════
# 3. Actualizar JSON de textos (añadir tecnica_nivel + renumerar)
# ═══════════════════════════════════════════════════════════════
header(3, "Actualizar JSON de textos (añadir tecnica_nivel)")

json_txt_path = Path("scripts/_lectura_textos_demo.json")
textos = json.loads(json_txt_path.read_text(encoding="utf-8"))

n_ej_actualizados = 0
for texto in textos:
    for ej in texto.get("ejercicios", []):
        num_global = ej.get("tecnica_numero")
        if num_global in mapeo:
            nivel, num_nuevo = mapeo[num_global]
            ej["tecnica_nivel"] = nivel
            ej["tecnica_numero"] = num_nuevo
            n_ej_actualizados += 1

json_txt_path.write_text(
    json.dumps(textos, ensure_ascii=False, indent=2),
    encoding="utf-8",
)
print(f"  [OK] {json_txt_path.name} actualizado")
print(f"  Ejercicios actualizados: {n_ej_actualizados}")
OK.append(f"JSON textos actualizado ({n_ej_actualizados} ejercicios)")


# ═══════════════════════════════════════════════════════════════
# 4. Adaptar seed_lectura_tecnicas (usar numero del JSON tal cual)
# ═══════════════════════════════════════════════════════════════
header(4, "Adaptar seed_lectura_tecnicas (usar numero del JSON tal cual)")

p_seed = Path("core/management/commands/seed_lectura_tecnicas.py")
c = p_seed.read_text(encoding="utf-8")

# Ya está adaptado con nivel_mcer + numero. Solo verificar.
if "nivel_mcer=t[" in c and "numero=t[" in c:
    print("  [OK] seed ya usa nivel_mcer + numero")
    OK.append("seed tecnicas OK")
else:
    print("  [FAIL] seed no usa nivel_mcer + numero")
    FAILS.append("seed tecnicas no adaptado")


# ═══════════════════════════════════════════════════════════════
# 5. Adaptar seed_lectura_textos (leer tecnica_nivel + tecnica_numero)
# ═══════════════════════════════════════════════════════════════
header(5, "Adaptar seed_lectura_textos (leer tecnica_nivel + tecnica_numero)")

p_seed2 = Path("core/management/commands/seed_lectura_textos.py")
c2 = p_seed2.read_text(encoding="utf-8")

# Verificar que ya lee tecnica_nivel
if 'e["tecnica_nivel"]' in c2:
    print("  [OK] seed ya lee tecnica_nivel")
    OK.append("seed textos OK")
else:
    # Aplicar fix
    OLD = '''                    tecnica = TecnicaLectura.objects.get(
                        nivel_mcer=t["nivel_mcer"],
                        numero=e["tecnica_numero"],
                    )'''
    NEW = '''                    tecnica = TecnicaLectura.objects.get(
                        nivel_mcer=e["tecnica_nivel"],
                        numero=e["tecnica_numero"],
                    )'''
    if OLD in c2:
        c2 = c2.replace(OLD, NEW, 1)
        p_seed2.write_text(c2, encoding="utf-8")
        print(f"  [OK] seed actualizado ({p_seed2.stat().st_size} bytes)")
        OK.append("seed textos adaptado")
    else:
        print("  [WARN] no se encontro el patron exacto. Revisar.")
        # Mostrar lineas con tecnica_numero
        for i, line in enumerate(c2.split("\n"), 1):
            if "tecnica_numero" in line or "nivel_mcer" in line:
                print(f"    {i:3d}: {line.strip()}")
        FAILS.append("seed textos: patron no encontrado")


# ═══════════════════════════════════════════════════════════════
# 6. Re-sembrar
# ═══════════════════════════════════════════════════════════════
header(6, "Re-sembrar (tecnicas + textos)")

import subprocess
PY = r"E:\PythonPortable_Django5\python.exe"

def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=120)
    return r.returncode == 0, r.stdout.strip()

ok1, out1 = run(PY + " manage.py seed_lectura_tecnicas 2>&1")
print(f"  seed_tecnicas: {'OK' if ok1 else 'FAIL'}")
print(f"    {out1[:300]}")
if not ok1:
    FAILS.append("seed_tecnicas falla")

ok2, out2 = run(PY + " manage.py seed_lectura_textos 2>&1")
print(f"  seed_textos: {'OK' if ok2 else 'FAIL'}")
print(f"    {out2[:300]}")
if not ok2:
    FAILS.append("seed_textos falla")


# ═══════════════════════════════════════════════════════════════
# 7. Verificar cobertura 100/100
# ═══════════════════════════════════════════════════════════════
header(7, "Verificar cobertura 100/100")

n_tec = TecnicaLectura.objects.count()
n_ej = EjercicioLectura.objects.count()
cubiertas = set(EjercicioLectura.objects.values_list("tecnica_id", flat=True))
n_cub = TecnicaLectura.objects.filter(id__in=cubiertas).count()
sin = TecnicaLectura.objects.exclude(id__in=cubiertas)

print(f"  TecnicaLectura:   {n_tec} (esperado 100)")
print(f"  EjercicioLectura: {n_ej} (esperado 106)")
print(f"  Cobertura:        {n_cub}/{n_tec}")

if n_tec == 100 and n_ej == 106 and n_cub == 100:
    print("  [OK] Todo correcto")
    OK.append("Cobertura 100/100")
else:
    print(f"  [FAIL] n_tec={n_tec}, n_ej={n_ej}, n_cub={n_cub}")
    if sin.exists():
        print(f"  Sin cobertura: {[t.numero for t in sin.order_by('nivel_mcer', 'numero')]}")
    FAILS.append(f"Estado inconsistente: tec={n_tec}, ej={n_ej}, cub={n_cub}")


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
    print("RECUPERACION COMPLETA. Listo para commit.")
    print("=" * 60)
    print()
    print("Siguiente:")
    print("  git add scripts/_lectura_tecnicas_demo.json \\")
    print("          scripts/_lectura_textos_demo.json \\")
    print("          core/management/commands/seed_lectura_tecnicas.py \\")
    print("          core/management/commands/seed_lectura_textos.py")
    print("  git commit -m \"fix(lectura): Fase 0 - recuperacion de datos (JSON renumerado + seeds)\"")
    print("  git tag -a v3.0.1-lectura-seeds -m \"Fase 0: seeds y JSON adaptados\"")
    print("  git push origin main")
    print("  git push origin v3.0.1-lectura-seeds")