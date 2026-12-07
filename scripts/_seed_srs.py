"""
SEED: ProgresoTecnicaLectura
Crea datos SRS realistas para testear la UI nueva de flashcards.

Idempotente: si ya hay registros para el usuario, no duplica.
"""
import os
import sys
import random
from datetime import date, timedelta

sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.utils import timezone
from django.contrib.auth import get_user_model

try:
    from core.models_lectura import ProgresoTecnicaLectura, TecnicaLectura
except ImportError:
    from core.models import ProgresoTecnicaLectura
    from core.models_lectura import TecnicaLectura

User = get_user_model()
HOY = date.today()
AHORA = timezone.now()

print("=" * 78)
print("SEED: ProgresoTecnicaLectura")
print("=" * 78)

# ── 1. Elegir usuarios ─────────────────────────────────────────
usuarios = list(User.objects.filter(username__regex=r"^est_pilot_0(0[1-5])$")[:5])
if not usuarios:
    usuarios = list(User.objects.filter(is_staff=False)[:5])

if not usuarios:
    print("[FAIL] No hay usuarios para seedear")
    sys.exit(1)

print(f"\n[1] Usuarios: {[u.username for u in usuarios]}")

# ── 2. Elegir tecnicas A1 y A2 ─────────────────────────────────
tecnicas = list(TecnicaLectura.objects.filter(nivel_mcer__in=["A1", "A2"])[:60])
if not tecnicas:
    print("[FAIL] No hay tecnicas A1/A2")
    sys.exit(1)

print(f"[2] Tecnicas disponibles: {len(tecnicas)}")

# ── 3. Generar progreso ────────────────────────────────────────
print("\n[3] Generando progreso SRS...")

creados = 0
existentes = 0
random.seed(42)

for usuario in usuarios:
    # 20 tecnicas por usuario
    seleccion = random.sample(tecnicas, min(20, len(tecnicas)))

    for tecnica in seleccion:
        if ProgresoTecnicaLectura.objects.filter(usuario=usuario, tecnica=tecnica).exists():
            existentes += 1
            continue

        # Distribucion realista de estados
        estado = random.choices(
            ["no_iniciada", "en_progreso", "dominada"],
            weights=[40, 35, 25],
        )[0]

        if estado == "no_iniciada":
            intervalo = 0
            facilidad = 2.5
            repeticiones = 0
            proxima = HOY
            ultima = AHORA
            intentos = 0
        elif estado == "en_progreso":
            intervalo = random.choice([1, 2, 3, 5, 7])
            facilidad = random.uniform(2.0, 2.4)
            repeticiones = random.randint(1, 4)
            proxima = HOY + timedelta(days=random.randint(1, 7))
            ultima = AHORA - timedelta(days=random.randint(1, 5))
            intentos = repeticiones
        else:  # dominada
            intervalo = random.choice([15, 21, 30, 45, 60])
            facilidad = random.uniform(2.4, 2.8)
            repeticiones = random.randint(5, 10)
            proxima = HOY + timedelta(days=random.randint(10, 30))
            ultima = AHORA - timedelta(days=random.randint(3, 15))
            intentos = repeticiones

        ProgresoTecnicaLectura.objects.create(
            usuario=usuario,
            tecnica=tecnica,
            estado=estado,
            intentos=intentos,
            intervalo_dias=intervalo,
            facilidad=round(facilidad, 2),
            repeticiones=repeticiones,
            proxima_revision=proxima,
            ultima_revision=ultima,
            actualizado_en=ultima,
        )
        creados += 1

print(f"\n[OK] Creados:      {creados}")
print(f"[OK] Ya existian:  {existentes}")
print(f"[OK] Total:        {ProgresoTecnicaLectura.objects.count()}")

# ── 4. Forzar algunas cartas vencidas hoy ──────────────────────
# Para que la UI muestre "X cartas vencidas" al abrirse
print("\n[4] Forzando cartas vencidas para testear la UI...")

for usuario in usuarios:
    vencidas = ProgresoTecnicaLectura.objects.filter(
        usuario=usuario,
        estado__in=["no_iniciada", "en_progreso"],
    ).order_by("?")[:5]

    for prog in vencidas:
        prog.proxima_revision = HOY - timedelta(days=random.randint(1, 3))
        prog.save(update_fields=["proxima_revision"])

print(f"[OK] Cartas vencidas totales: {ProgresoTecnicaLectura.objects.filter(proxima_revision__lt=HOY).count()}")

# ── 5. Resumen final ───────────────────────────────────────────
print("\n" + "=" * 78)
print("SEED COMPLETO")
print("=" * 78)

from django.db.models import Count
estados = ProgresoTecnicaLectura.objects.values("estado").annotate(n=Count("id"))
print("\nDistribucion por estado:")
for e in estados:
    print(f"  {e['estado']:<15} {e['n']:>5}")

vencidas = ProgresoTecnicaLectura.objects.filter(proxima_revision__lt=HOY).count()
print(f"\nCartas vencidas para testear: {vencidas}")
print()
print("SIGUIENTE: recarga /lectura/flashcards/ y deberias ver 'X de 25 completadas'")