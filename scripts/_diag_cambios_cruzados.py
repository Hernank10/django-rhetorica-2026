import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
EJ = apps.get_model("core", "EjercicioLectura")
TX = apps.get_model("core", "Texto")

print("=" * 80)
print("  CAMBIOS CRUZADOS: ejercicios que han cambiado de texto")
print("=" * 80)

# Textos que hemos tocado (cerrados o en curso)
textos_cerrados = [1, 14, 21, 35, 48, 49, 51]
# Textos que han recibido ejercicios de otros
textos_receptores = [2, 7, 13, 16, 47, 52, 56]

print("\n[1] Ejercicios por texto (todos los 64):")
print(f"{'id':>4}  {'nivel':>5}  {'ejs':>4}  titulo")
print("-" * 70)
for tx in TX.objects.all().order_by("id"):
    n = EJ.objects.filter(texto=tx).count()
    flag = ""
    if tx.id in textos_cerrados:
        flag = "  <-- cerrado/ tocado"
    elif tx.id in textos_receptores:
        flag = "  <-- receptor"
    print(f"{tx.id:>4}  {tx.nivel_mcer:>5}  {n:>4}  {tx.titulo[:45]}{flag}")

print("\n[2] Ejercicios que han cambiado de texto (por técnico):")
# Buscar ejercicios que están en un texto distinto al que "deberían" por su contenido
# Es heurístico: si el enunciado menciona un personaje/lugar de otro texto, es sospechoso
print("  (revisar manualmente los textos receptores: 13, 16, 47, 52)")
print("  Ya se hizo en el sprint del 14 y del 51. Los movimientos fueron:")
print("    14 -> 16: 276 (vacas), 871 (huevo), 1428 (perro/plural)")
print("    14 -> 13: 1433 (Lucía/Toby), 1394 (perro perdido)")
print("    14 -> 47: 1345 (Ana trabaja), 834 (Ana oficio), 836 (Ana niños), 837 (Ana tarde), 1374 (Ana feliz)")
print("    14 -> 52: 1409 (cafetería)")
print("    51 -> 48: 1413 (narrador primera persona)")
print("    51 -> 47: 1351 (Ana se despierta)")
print("    51 -> 13: 1360 (Lucía parque)")
print("    51 -> 16: 275 (refrán)")
print("    21 -> 2/7/56: 1686 (Marta), 1702 (artículos 2023-2024), etc.")

print("\n[3] Verificación de cobertura B1:")
from django.apps import apps as django_apps
TL = django_apps.get_model("core", "TecnicaLectura")
tecnicas_b1 = TL.objects.filter(nivel_mcer="B1")
huerfanas = [t for t in tecnicas_b1 if EJ.objects.filter(tecnica=t).count() == 0]
print(f"  Tecnicas B1 totales: {tecnicas_b1.count()}")
print(f"  Tecnicas B1 huerfanas: {len(huerfanas)}")
for t in huerfanas:
    print(f"    #{t.numero}: {t.titulo}")

print("\n[4] Resumen por nivel:")
for nivel in ["A1", "A2", "B1", "B2", "C1", "C2"]:
    textos = TX.objects.filter(nivel_mcer=nivel)
    total_ejs = sum(EJ.objects.filter(texto=tx).count() for tx in textos)
    print(f"  {nivel}: {textos.count()} textos, {total_ejs} ejercicios")

print("\n" + "=" * 80)
print("  FIN")
print("=" * 80)