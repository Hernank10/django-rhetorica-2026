"""
DIAGNOSTICO: ProgresoTecnicaLectura
Solo lectura. NO modifica nada.

Objetivo: entender qué datos SRS ya tenemos antes de disenar la nueva
interfaz de flashcards (carta flip + 3 botones + estado SRS visible).

Secciones:
  [1] Modelo: campos, relaciones, meta
  [2] Totales: registros, usuarios, tecnicas
  [3] Distribucion por estado
  [4] Distribucion SRS: facilidad, intervalo, repeticiones
  [5] Actividad: usuarios activos, ultima actualizacion
  [6] Proximas revisiones (vencidas hoy, en 7 dias, olvidadas)
  [7] Data quality: nulls, outliers, huerfanos
  [8] Cobertura: tecnicas con/sin progreso por nivel
  [9] Top usuarios y top tecnicas
  [10] Resumen + recomendaciones para la nueva UI
"""
import os
import sys
from datetime import date, timedelta

sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.db.models import Count, Avg, Min, Max, Q
from django.utils import timezone

# Imports defensivos
try:
    from core.models_lectura import ProgresoTecnicaLectura, TecnicaLectura
except ImportError:
    from core.models import ProgresoTecnicaLectura
    from core.models_lectura import TecnicaLectura

from django.contrib.auth import get_user_model
User = get_user_model()


def header(n, title):
    print()
    print("=" * 78)
    print(f"[{n}] {title}")
    print("=" * 78)


def sub(title):
    print(f"\n  -- {title} --")


# ══════════════════════════════════════════════════════════════════
# [1] MODELO
# ══════════════════════════════════════════════════════════════════
header(1, "Modelo ProgresoTecnicaLectura")

print(f"  Modelo:      {ProgresoTecnicaLectura._meta.label}")
print(f"  Verbose:     {ProgresoTecnicaLectura._meta.verbose_name}")
print(f"  Managed:     {ProgresoTecnicaLectura._meta.managed}")

sub("Campos")
for f in ProgresoTecnicaLectura._meta.fields:
    tipo = f.__class__.__name__
    extra = ""
    if f.is_relation:
        extra = f" -> {f.related_model._meta.label}"
    elif f.choices:
        extra = f" (choices: {len(f.choices)})"
    print(f"    {f.name:<22} {tipo:<15}{extra}")

sub("Choices de 'estado'")
try:
    estado_field = ProgresoTecnicaLectura._meta.get_field("estado")
    if estado_field.choices:
        for val, label in estado_field.choices:
            print(f"    {val!r:<20} -> {label}")
    else:
        print("    (sin choices — es un CharField libre)")
except Exception as e:
    print(f"    (no se pudo inspeccionar: {e})")

sub("Tipos de campos de fecha")
for nombre in ["proxima_revision", "ultima_revision", "actualizado_en"]:
    try:
        f = ProgresoTecnicaLectura._meta.get_field(nombre)
        print(f"    {nombre:<22} {f.__class__.__name__}")
    except Exception:
        print(f"    {nombre:<22} (no existe)")

# Detectar si proxima_revision es Date o DateTime para comparar bien
try:
    _pr_field = ProgresoTecnicaLectura._meta.get_field("proxima_revision")
    _es_datetime = _pr_field.__class__.__name__ == "DateTimeField"
except Exception:
    _es_datetime = False

HOY = date.today()
AHORA = timezone.now()
REF = AHORA if _es_datetime else HOY
MAÑANA = REF + timedelta(days=1) if _es_datetime else HOY + timedelta(days=1)
EN_7 = REF + timedelta(days=7) if _es_datetime else HOY + timedelta(days=7)


# ══════════════════════════════════════════════════════════════════
# [2] TOTALES
# ══════════════════════════════════════════════════════════════════
header(2, "Totales")

total = ProgresoTecnicaLectura.objects.count()
n_usuarios = ProgresoTecnicaLectura.objects.values("usuario").distinct().count()
n_tecnicas = ProgresoTecnicaLectura.objects.values("tecnica").distinct().count()

n_usuarios_total = User.objects.count()
n_tecnicas_total = TecnicaLectura.objects.count()

print(f"  Registros de progreso:    {total}")
print(f"  Usuarios con progreso:    {n_usuarios} / {n_usuarios_total}")
print(f"  Tecnicas con progreso:    {n_tecnicas} / {n_tecnicas_total}")

if n_usuarios_total > 0:
    pct_users = n_usuarios * 100 / n_usuarios_total
    print(f"  Cobertura usuarios:       {pct_users:.1f}%")
if n_tecnicas_total > 0:
    pct_tec = n_tecnicas * 100 / n_tecnicas_total
    print(f"  Cobertura tecnicas:       {pct_tec:.1f}%")

if total == 0:
    print("\n  [WARN] No hay registros de ProgresoTecnicaLectura.")
    print("         El sistema SRS no esta en uso (o se borro).")
elif total < 100:
    print(f"\n  [WARN] Solo {total} registros. Datos escasos para analisis.")
else:
    print(f"\n  [OK] Datos suficientes para analisis ({total} registros).")


# ══════════════════════════════════════════════════════════════════
# [3] DISTRIBUCION POR ESTADO
# ══════════════════════════════════════════════════════════════════
header(3, "Distribucion por 'estado'")

try:
    estados = ProgresoTecnicaLectura.objects.values("estado").annotate(n=Count("id")).order_by("-n")
    print(f"  {'Estado':<20} {'Cantidad':>10} {'%':>8}")
    print(f"  {'-'*20} {'-'*10} {'-'*8}")
    for e in estados:
        pct = e["n"] * 100 / total if total else 0
        print(f"  {str(e['estado']):<20} {e['n']:>10} {pct:>7.1f}%")
except Exception as e:
    print(f"  [WARN] No se pudo agrupar por estado: {e}")


# ══════════════════════════════════════════════════════════════════
# [4] DISTRIBUCION SRS
# ══════════════════════════════════════════════════════════════════
header(4, "Distribucion SRS (facilidad, intervalo, repeticiones)")

sub("facilidad (SM-2: rango tipico 1.3 - 2.5)")
try:
    agg = ProgresoTecnicaLectura.objects.aggregate(
        n=Count("id"),
        avg=Avg("facilidad"),
        min=Min("facilidad"),
        max=Max("facilidad"),
    )
    if agg["n"]:
        print(f"    n:    {agg['n']}")
        print(f"    avg:  {agg['avg']:.2f}" if agg['avg'] is not None else "    avg:  —")
        print(f"    min:  {agg['min']}")
        print(f"    max:  {agg['max']}")
        # Outliers
        fuera = ProgresoTecnicaLectura.objects.filter(
            Q(facilidad__lt=1.3) | Q(facilidad__gt=2.5)
        ).count()
        if fuera:
            print(f"    [WARN] {fuera} registros fuera de rango [1.3, 2.5]")
        else:
            print(f"    [OK] Todos los valores dentro de rango")
    else:
        print("    (sin registros)")
except Exception as e:
    print(f"    [WARN] {e}")

sub("intervalo_dias")
try:
    agg = ProgresoTecnicaLectura.objects.aggregate(
        n=Count("id"),
        avg=Avg("intervalo_dias"),
        min=Min("intervalo_dias"),
        max=Max("intervalo_dias"),
    )
    if agg["n"]:
        print(f"    avg:  {agg['avg']:.1f} dias" if agg['avg'] is not None else "    avg:  —")
        print(f"    min:  {agg['min']}")
        print(f"    max:  {agg['max']}")
        # Distribucion por buckets
        print("    Buckets:")
        for nombre, q in [
            ("0 (nueva)", Q(intervalo_dias=0)),
            ("1-3 dias", Q(intervalo_dias__gte=1, intervalo_dias__lte=3)),
            ("4-7 dias", Q(intervalo_dias__gte=4, intervalo_dias__lte=7)),
            ("8-21 dias", Q(intervalo_dias__gte=8, intervalo_dias__lte=21)),
            ("22-60 dias", Q(intervalo_dias__gte=22, intervalo_dias__lte=60)),
            ("60+ dias", Q(intervalo_dias__gt=60)),
        ]:
            n = ProgresoTecnicaLectura.objects.filter(q).count()
            pct = n * 100 / agg["n"]
            print(f"      {nombre:<15} {n:>6}  ({pct:>5.1f}%)")
    else:
        print("    (sin registros)")
except Exception as e:
    print(f"    [WARN] {e}")

sub("repeticiones")
try:
    agg = ProgresoTecnicaLectura.objects.aggregate(
        n=Count("id"),
        avg=Avg("repeticiones"),
        min=Min("repeticiones"),
        max=Max("repeticiones"),
    )
    if agg["n"]:
        print(f"    avg:  {agg['avg']:.1f}" if agg['avg'] is not None else "    avg:  —")
        print(f"    min:  {agg['min']}")
        print(f"    max:  {agg['max']}")
        # Cuantas nunca repasadas (repeticiones=0)
        n_cero = ProgresoTecnicaLectura.objects.filter(repeticiones=0).count()
        print(f"    Sin repasar (0):  {n_cero}  ({n_cero*100/agg['n']:.1f}%)")
    else:
        print("    (sin registros)")
except Exception as e:
    print(f"    [WARN] {e}")


# ══════════════════════════════════════════════════════════════════
# [5] ACTIVIDAD
# ══════════════════════════════════════════════════════════════════
header(5, "Actividad de usuarios")

sub("Ultima actualizacion por usuario")
try:
    ultimo = ProgresoTecnicaLectura.objects.aggregate(
        ult=Max("actualizado_en"),
        primer=Min("actualizado_en"),
    )
    if ultimo["ult"]:
        print(f"    Primera actualizacion:  {ultimo['primer']}")
        print(f"    Ultima actualizacion:   {ultimo['ult']}")
        delta = AHORA - ultimo["ult"] if not _es_datetime else AHORA - ultimo["ult"]
        try:
            print(f"    Hace:                   {delta}")
        except Exception:
            pass
    else:
        print("    (sin datos)")
except Exception as e:
    print(f"    [WARN] {e}")

sub("Usuarios activos en ultimos N dias")
try:
    for dias in [7, 30, 90]:
        desde = AHORA - timedelta(days=dias) if _es_datetime else HOY - timedelta(days=dias)
        n = ProgresoTecnicaLectura.objects.filter(
            actualizado_en__gte=desde
        ).values("usuario").distinct().count()
        print(f"    Ultimos {dias:>3} dias: {n} usuarios")
except Exception as e:
    print(f"    [WARN] {e}")


# ══════════════════════════════════════════════════════════════════
# [6] PROXIMAS REVISIONES (SRS health)
# ══════════════════════════════════════════════════════════════════
header(6, "Proximas revisiones")

try:
    n_total = ProgresoTecnicaLectura.objects.count()
    if n_total == 0:
        print("  (sin registros)")
    else:
        sub("Vencimiento")
        buckets = [
            ("Vencidas (antes de hoy)", ProgresoTecnicaLectura.objects.filter(proxima_revision__lt=REF).count()),
            ("Vencen hoy",             ProgresoTecnicaLectura.objects.filter(proxima_revision=REF).count()),
            ("Vencen en 1-3 dias",     ProgresoTecnicaLectura.objects.filter(proxima_revision__gt=REF, proxima_revision__lte=REF + timedelta(days=3) if not _es_datetime else REF + timedelta(days=3)).count()),
            ("Vencen en 4-7 dias",     ProgresoTecnicaLectura.objects.filter(proxima_revision__gt=REF + timedelta(days=3) if not _es_datetime else REF + timedelta(days=3), proxima_revision__lte=EN_7).count()),
            ("Vencen en 7+ dias",      ProgresoTecnicaLectura.objects.filter(proxima_revision__gt=EN_7).count()),
        ]
        for nombre, n in buckets:
            pct = n * 100 / n_total
            print(f"    {nombre:<25} {n:>6}  ({pct:>5.1f}%)")

        sub("Estado del sistema SRS")
        vencidas = ProgresoTecnicaLectura.objects.filter(proxima_revision__lt=REF).count()
        vencen_hoy = ProgresoTecnicaLectura.objects.filter(proxima_revision=REF).count()
        if vencidas == 0 and vencen_hoy == 0:
            print("    [OK] No hay tarjetas vencidas. SRS al dia.")
        elif vencidas > 0:
            pct = vencidas * 100 / n_total
            print(f"    [WARN] {vencidas} tarjetas vencidas ({pct:.1f}%).")
            print(f"           SRS con backlog — conviene una sesion de repaso.")
        else:
            print(f"    [OK] {vencen_hoy} tarjetas vencen hoy.")
except Exception as e:
    print(f"  [WARN] {e}")


# ══════════════════════════════════════════════════════════════════
# [7] DATA QUALITY
# ══════════════════════════════════════════════════════════════════
header(7, "Data quality")

sub("Registros huerfanos (FK rotas)")
try:
    huerfanas_user = ProgresoTecnicaLectura.objects.filter(usuario__isnull=True).count()
    huerfanas_tec = ProgresoTecnicaLectura.objects.filter(tecnica__isnull=True).count()
    if huerfanas_user or huerfanas_tec:
        print(f"    [WARN] usuario NULL:  {huerfanas_user}")
        print(f"    [WARN] tecnica NULL:  {huerfanas_tec}")
    else:
        print("    [OK] Sin FK rotas")
except Exception as e:
    print(f"    [WARN] {e}")

sub("Duplicados (mismo usuario + tecnica)")
try:
    dup = (ProgresoTecnicaLectura.objects
           .values("usuario", "tecnica")
           .annotate(n=Count("id"))
           .filter(n__gt=1)
           .count())
    if dup:
        print(f"    [WARN] {dup} pares (usuario, tecnica) duplicados")
    else:
        print("    [OK] Sin duplicados")
except Exception as e:
    print(f"    [WARN] {e}")

sub("Valores negativos")
try:
    n_neg_int = ProgresoTecnicaLectura.objects.filter(intervalo_dias__lt=0).count()
    n_neg_rep = ProgresoTecnicaLectura.objects.filter(repeticiones__lt=0).count()
    if n_neg_int or n_neg_rep:
        print(f"    [WARN] intervalo_dias < 0: {n_neg_int}")
        print(f"    [WARN] repeticiones < 0:   {n_neg_rep}")
    else:
        print("    [OK] Sin valores negativos")
except Exception as e:
    print(f"    [WARN] {e}")

sub("proxima_revision vs ultima_revision")
try:
    invertidas = ProgresoTecnicaLectura.objects.filter(
        proxima_revision__lt=ProgresoTecnicaLectura.objects.values("ultima_revision")
    ) if False else 0
    # Comprobacion directa: proxima < ultima (no tiene sentido)
    from django.db.models import F
    invertidas = ProgresoTecnicaLectura.objects.filter(proxima_revision__lt=F("ultima_revision")).count()
    if invertidas:
        print(f"    [WARN] {invertidas} registros con proxima_revision < ultima_revision (inconsistente)")
    else:
        print("    [OK] Sin inconsistencias de fechas")
except Exception as e:
    print(f"    [WARN] {e}")


# ══════════════════════════════════════════════════════════════════
# [8] COBERTURA POR NIVEL
# ══════════════════════════════════════════════════════════════════
header(8, "Cobertura: tecnicas con/sin progreso por nivel")

try:
    niveles = ["A1", "A2", "B1", "B2", "C1", "C2"]
    print(f"  {'Nivel':<6} {'Total tec':>10} {'Con progreso':>14} {'Sin progreso':>14}")
    print(f"  {'-'*6} {'-'*10} {'-'*14} {'-'*14}")
    for nivel in niveles:
        total_nivel = TecnicaLectura.objects.filter(nivel=nivel).count()
        con_prog = (ProgresoTecnicaLectura.objects
                    .filter(tecnica__nivel=nivel)
                    .values("tecnica").distinct().count())
        sin_prog = total_nivel - con_prog
        print(f"  {nivel:<6} {total_nivel:>10} {con_prog:>14} {sin_prog:>14}")
except Exception as e:
    print(f"  [WARN] {e}")


# ══════════════════════════════════════════════════════════════════
# [9] TOP USUARIOS Y TECNICAS
# ══════════════════════════════════════════════════════════════════
header(9, "Top usuarios y top tecnicas")

sub("Top 10 usuarios por cantidad de registros")
try:
    top_users = (ProgresoTecnicaLectura.objects
                 .values("usuario__username")
                 .annotate(n=Count("id"))
                 .order_by("-n")[:10])
    for i, u in enumerate(top_users, 1):
        print(f"    {i:>2}. {u['usuario__username']:<30} {u['n']:>6} registros")
except Exception as e:
    print(f"    [WARN] {e}")

sub("Top 10 tecnicas mas trackeadas")
try:
    top_tec = (ProgresoTecnicaLectura.objects
               .values("tecnica__id", "tecnica__titulo" if hasattr(TecnicaLectura, "titulo") else "tecnica__nombre")
               .annotate(n=Count("id"))
               .order_by("-n")[:10])
    for i, t in enumerate(top_tec, 1):
        campo = "titulo" if "titulo" in t else "nombre"
        nombre = t.get(f"tecnica__{campo}", "—")
        print(f"    {i:>2}. {str(nombre)[:50]:<50} {t['n']:>6} usuarios")
except Exception as e:
    print(f"    [WARN] {e}")


# ══════════════════════════════════════════════════════════════════
# [10] RESUMEN + RECOMENDACIONES
# ══════════════════════════════════════════════════════════════════
header(10, "RESUMEN Y RECOMENDACIONES")

print(f"\n  Modelo listo para la nueva UI de flashcards:")
print(f"  {'='*70}")

# Verificar campos necesarios para la UI
campos_requeridos = {
    "usuario":     "propietario del progreso",
    "tecnica":     "carta que se repasa",
    "estado":      "para mostrar badge (nueva/en repaso/madura)",
    "facilidad":   "para calcular siguiente intervalo",
    "intervalo_dias": "para mostrar 'proxima revision en N dias'",
    "repeticiones":   "para mostrar 'repasada N veces'",
    "proxima_revision": "para saber si vence hoy",
    "ultima_revision":  "para historial",
}

print(f"\n  Campos para la UI:")
for campo, uso in campos_requeridos.items():
    existe = hasattr(ProgresoTecnicaLectura, campo)
    print(f"    [{'OK' if existe else 'FALTA'}] {campo:<18} — {uso}")

print(f"\n  Datos disponibles:")
print(f"    Registros:              {total}")
print(f"    Usuarios con progreso:  {n_usuarios}/{n_usuarios_total}")
print(f"    Tecnicas con progreso:  {n_tecnicas}/{n_tecnicas_total}")

# Recomendaciones
print(f"\n  RECOMENDACIONES para la nueva UI:")
print(f"  {'='*70}")

recomendaciones = []

if total == 0:
    recomendaciones.append("No hay datos SRS. La UI mostrara siempre '0 cartas vencidas'. Considera generar datos de prueba (ver script _seed_progreso_srs.py).")

if n_usuarios > 0 and n_usuarios < 5:
    recomendaciones.append(f"Solo {n_usuarios} usuarios tienen progreso SRS. Los tests manuales con 1 usuario son suficientes.")

if total > 0:
    vencidas = ProgresoTecnicaLectura.objects.filter(proxima_revision__lt=REF).count()
    if vencidas > 0:
        recomendaciones.append(f"{vencidas} tarjetas vencidas. La nueva UI debe priorizar 'repaso vencido' como CTA principal.")
    else:
        recomendaciones.append("No hay tarjetas vencidas. La UI debe mostrar 'SRS al dia' y ofrecer 'nueva sesion' como CTA secundaria.")

if n_tecnicas < n_tecnicas_total * 0.5:
    recomendaciones.append(f"Solo {n_tecnicas}/{n_tecnicas_total} tecnicas tienen progreso. La UI de 'sesion' debe permitir arrancar desde cero.")

recomendaciones.append("Anadir badge de estado (nueva/en repaso/madura) en la carta — usa campo 'estado'.")
recomendaciones.append("Anadir contador 'proxima revision: en N dias' — usa 'proxima_revision'.")
recomendaciones.append("3 botones (No / Casi / Si) que actualicen 'facilidad', 'intervalo_dias', 'repeticiones', 'proxima_revision'.")
recomendaciones.append("Mantener el endpoint POST /flashcards/verificar/ actual como API de calificacion (ya existe).")

for i, r in enumerate(recomendaciones, 1):
    print(f"    {i}. {r}")

print()
print("=" * 78)
print("*** DIAGNOSTICO COMPLETO — sin cambios en BD ***")
print("=" * 78)