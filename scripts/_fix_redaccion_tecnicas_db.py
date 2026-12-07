"""_fix_redaccion_tecnicas_db.py - Titulos DB de EjercicioLinguistico.redaccion"""
import sys, os, subprocess
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

APPLY = "--apply" in sys.argv
from core.models import EjercicioLinguistico

FIXES = [
    ("Oracion simple: sujeto + verbo + objeto", "Oración simple: sujeto + verbo + objeto"),
    ("Oracion simple: atributiva",              "Oración simple: atributiva"),
    ("Parrafo narrativo breve",                 "Párrafo narrativo breve"),
    ("Parrafo narrativo con punto de giro",     "Párrafo narrativo con punto de giro"),
    ("Parrafo descriptivo de un lugar",         "Párrafo descriptivo de un lugar"),
    ("Parrafo descriptivo de una persona",      "Párrafo descriptivo de una persona"),
    ("Parrafo argumentativo con tesis",         "Párrafo argumentativo con tesis"),
    ("Parrafo argumentativo con objecion",      "Párrafo argumentativo con objeción"),
    ("Parrafo expositivo con definicion",       "Párrafo expositivo con definición"),
    ("Parrafo expositivo de proceso",           "Párrafo expositivo de proceso"),
]

print(f"FIX DB EjercicioLinguistico  [{'APPLY' if APPLY else 'DRY-RUN'}]")
print("=" * 78)

# Safety: buscar dependencias hardcoded
print("\n[Safety] Buscando codigo que dependa de los titulos exactos:")
for viejo, _ in FIXES:
    r = subprocess.run(['git', 'grep', '-l', viejo, '--', '*.py'], capture_output=True, text=True)
    files = [l for l in r.stdout.strip().split('\n') if l and not l.startswith('core/migrations')]
    if files:
        print(f"  [WARN] '{viejo}' referenciado en: {files}")
    else:
        print(f"  [OK]   '{viejo}' sin referencias hardcoded")

# Buscar los ejercicios con esos titulos
print("\n[1] Ejercicios a corregir:")
total = 0
for viejo, nuevo in FIXES:
    qs = EjercicioLinguistico.objects.filter(es_redaccion=True, titulo=viejo)
    n = qs.count()
    if n:
        print(f"  [{n}x] '{viejo[:50]}'")
        total += n
    else:
        print(f"  [0x]  '{viejo[:50]}'  <- no existe")

print(f"\n  Total a corregir: {total}")

if APPLY:
    print("\n[APPLY] Actualizando...")
    actualizados = 0
    for viejo, nuevo in FIXES:
        n = EjercicioLinguistico.objects.filter(es_redaccion=True, titulo=viejo).update(titulo=nuevo)
        actualizados += n
    print(f"[APPLY] {actualizados} ejercicios actualizados")

    # Sanity
    print("\n[VERIFY]")
    for viejo, nuevo in FIXES:
        restantes_v = EjercicioLinguistico.objects.filter(titulo=viejo).count()
        nuevos = EjercicioLinguistico.objects.filter(titulo=nuevo).count()
        print(f"  '{nuevo[:40]}': {nuevos} con titulo correcto, {restantes_v} con viejo")
else:
    print(f"\n[DRY-RUN] {total} cambios. Usa --apply.")