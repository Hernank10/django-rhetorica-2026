"""_diag_render_full.py - Diagnostico completo del proyecto (local o Render).

Cubre los 9 frentes trabajados:
  A. Settings y entorno
  B. Usuarios por rol
  C. Contenido MCER (tecnicas/textos/ejercicios)
  D. Integridad de datos (600, B1=100, cobertura)
  E. Admin: modelos + URLs HTTP reales
  F. Timezone: naive datetimes
  G. Dashboard: invariantes del onboarding
  H. Static files
  I. Deploy readiness (resumen accionable)

Modo: read-only (excepto un user temporal con cleanup garantizado).

Uso:
    python scripts/_diag_render_full.py
"""
import os, sys, traceback

# Robust path setup (funciona en local y en Render Shell)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "scripts" else HERE
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
if "." not in sys.path:
    sys.path.insert(0, ".")

# Settings: respeta DJANGO_SETTINGS_MODULE existente, si no, cae a dev
if "DJANGO_SETTINGS_MODULE" not in os.environ:
    for _c in ("django_retorica.settings.dev",
               "django_retorica.settings.production",
               "django_retorica.settings"):
        try:
            __import__(_c)
            os.environ["DJANGO_SETTINGS_MODULE"] = _c
            break
        except ImportError:
            continue

import django
django.setup()

from django.conf import settings
from django.apps import apps
from django.test import Client
from django.utils import timezone
from django.db import models as dj_models
from django.contrib.auth import get_user_model

U = get_user_model()
OK, WARN, FAILS, INFO = [], [], [], []

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

def safe_get(name):
    try:
        return apps.get_model("core", name)
    except LookupError:
        return None

# ═══════════════════════════════════════════════════════════════
header("A", "SETTINGS Y ENTORNO")
# ═══════════════════════════════════════════════════════════════
print(f"  SETTINGS_MODULE:      {os.environ.get('DJANGO_SETTINGS_MODULE')}")
print(f"  DEBUG:                {settings.DEBUG}")
print(f"  ALLOWED_HOSTS:        {settings.ALLOWED_HOSTS}")
print(f"  USE_TZ:               {settings.USE_TZ}")
print(f"  TIME_ZONE:            {settings.TIME_ZONE}")
print(f"  DATABASES.engine:     {settings.DATABASES['default']['ENGINE']}")
print(f"  STATIC_ROOT:          {settings.STATIC_ROOT}")
print(f"  STATICFILES_STORAGE:  {getattr(settings, 'STATICFILES_STORAGE', '(not set)')}")
print(f"  SECRET_KEY len:       {len(settings.SECRET_KEY)} chars")

if settings.DEBUG:
    WARN.append("DEBUG=True (en Render deberia ser False)")
if len(settings.SECRET_KEY) < 30:
    WARN.append(f"SECRET_KEY corta ({len(settings.SECRET_KEY)} chars, recomendado >=50)")
if not settings.STATIC_ROOT:
    WARN.append("STATIC_ROOT no configurado (Render necesita collectstatic)")
if settings.USE_TZ:
    OK.append("USE_TZ=True (correcto para Render)")

# ═══════════════════════════════════════════════════════════════
header("B", "USUARIOS POR ROL")
# ═══════════════════════════════════════════════════════════════
total_users = U.objects.count()
n_super = U.objects.filter(is_superuser=True).count()
n_staff = U.objects.filter(is_staff=True, is_superuser=False).count()
print(f"  Total usuarios:    {total_users}")
print(f"  Superusuarios:     {n_super}")
print(f"  Staff (no super):  {n_staff}")

prefijos = ["testest", "testprofe", "testadmin", "est_pilot", "admin_pilot", "prof_", "est_"]
print(f"\n  Por prefijo:")
for p in prefijos:
    n = U.objects.filter(username__startswith=p).count()
    if n:
        print(f"    {p:<15} {n}")
    else:
        print(f"    {p:<15} 0")

# Passwords testest001-009
print(f"\n  Passwords testest001-009:")
bad_pw = []
for i in range(1, 10):
    uname = f"testest{i:03d}"
    u = U.objects.filter(username=uname).first()
    if not u:
        continue
    if not u.check_password("Test1234!"):
        bad_pw.append(uname)
if bad_pw:
    print(f"    [WARN] {len(bad_pw)} con password distinto: {bad_pw[:3]}...")
    WARN.append(f"{len(bad_pw)} usuarios testest con password distinto")
else:
    print(f"    [OK] Ninguno con password distinto (o no existen)")
    OK.append("Passwords testest OK")

if total_users == 0:
    FAILS.append("DB sin usuarios — ejecutar seed")
elif total_users < 10:
    WARN.append(f"Solo {total_users} usuarios — seed incompleto?")
else:
    OK.append(f"{total_users} usuarios en DB")

# ═══════════════════════════════════════════════════════════════
header("C", "CONTENIDO MCER (tecnicas / textos / ejercicios)")
# ═══════════════════════════════════════════════════════════════
TL = safe_get("TecnicaLectura")
TX = safe_get("Texto")
EJ = safe_get("EjercicioLectura")
FC = safe_get("Flashcard")
CURSO = safe_get("Curso")
MOD = safe_get("Modulo")
LEC = safe_get("Leccion")
EVAL = safe_get("EvaluacionCurso")
PU = safe_get("ProgresoUsuario")

niveles = ["A1", "A2", "B1", "B2", "C1", "C2"]
if TL and TX and EJ:
    print(f"  {'Nivel':<5} {'Tecnicas':>10} {'Textos':>8} {'Ejercicios':>12} {'Flashcards':>12}")
    for nv in niveles:
        n_t = TL.objects.filter(nivel_mcer=nv).count()
        n_x = TX.objects.filter(nivel_mcer=nv).count()
        n_e = EJ.objects.filter(tecnica__nivel_mcer=nv).count()
        n_f = FC.objects.filter(tecnica__nivel_mcer=nv).count() if FC else 0
        print(f"  {nv:<5} {n_t:>10} {n_x:>8} {n_e:>12} {n_f:>12}")
    print(f"\n  Otros modelos:")
    for name, M in [("Curso", CURSO), ("Modulo", MOD), ("Leccion", LEC),
                    ("EvaluacionCurso", EVAL), ("ProgresoUsuario", PU)]:
        if M:
            print(f"    {name:<20} {M.objects.count()}")
else:
    print("  [FAIL] Modelos MCER no disponibles")
    FAILS.append("Modelos MCER (TecnicaLectura/Texto/EjercicioLectura) no existen")

# ═══════════════════════════════════════════════════════════════
header("D", "INTEGRIDAD DE DATOS")
# ═══════════════════════════════════════════════════════════════
if TL and TX and EJ:
    total_tec = TL.objects.count()
    total_ej = EJ.objects.count()
    print(f"  Total tecnicas:  {total_tec}")
    print(f"  Total ejercicios: {total_ej}")

    # 600 tecnicas
    if total_tec == 600:
        OK.append("TecnicaLectura.total == 600")
    else:
        FAILS.append(f"TecnicaLectura.total = {total_tec} (esperado 600)")

    # B1 = 100
    b1_count = TL.objects.filter(nivel_mcer="B1").count()
    if b1_count == 100:
        OK.append("B1 == 100")
    else:
        FAILS.append(f"B1 = {b1_count} (esperado 100)")

    # Cobertura A1/A2/B1
    print(f"\n  Cobertura (tecnicas con >=1 ejercicio):")
    cubiertas = set(EJ.objects.values_list("tecnica_id", flat=True))
    for nv in ["A1", "A2", "B1"]:
        tec = TL.objects.filter(nivel_mcer=nv)
        if tec.count() == 0:
            print(f"    {nv}: sin tecnicas")
            continue
        cub = tec.filter(id__in=cubiertas).count()
        pct = round(100 * cub / tec.count())
        mark = "OK" if cub == tec.count() else "FAIL"
        print(f"    [{mark}] {nv}: {cub}/{tec.count()} ({pct}%)")
        if cub != tec.count():
            WARN.append(f"{nv} cobertura {cub}/{tec.count()}")

    # B1 detalle si != 100
    if b1_count != 100:
        print(f"\n  B1 detalle (deberia ser 100):")
        from collections import Counter
        procesos = Counter(TL.objects.filter(nivel_mcer="B1").values_list("proceso", flat=True))
        for p, n in procesos.most_common():
            print(f"    {p[:40]:<40} {n}")

    # Textos por nivel
    n_txt = TX.objects.count()
    if n_txt == 0:
        FAILS.append("0 textos en DB")
    else:
        OK.append(f"{n_txt} textos")

    # Ejercicios por tecnica
    from collections import Counter
    ej_por_tec = Counter(EJ.objects.values_list("tecnica_id", flat=True))
    tec_sin_ej = [t for t in TL.objects.all() if ej_por_tec.get(t.id, 0) == 0]
    if tec_sin_ej:
        print(f"\n  {len(tec_sin_ej)} tecnicas SIN ejercicios (primeras 5):")
        for t in tec_sin_ej[:5]:
            print(f"    {t.nivel_mcer} #{t.numero} {t.titulo[:40]}")
        WARN.append(f"{len(tec_sin_ej)} tecnicas sin ejercicios")
    else:
        OK.append("Todas las tecnicas tienen >=1 ejercicio")

# ═══════════════════════════════════════════════════════════════
header("E", "ADMIN - modelos y URLs HTTP")
# ═══════════════════════════════════════════════════════════════
from django.contrib import admin
registered = admin.site._registry
print(f"  Modelos registrados: {len(registered)}")
for model, ma in sorted(registered.items(), key=lambda x: (x[0]._meta.app_label, x[0].__name__))[:20]:
    print(f"    {model._meta.app_label}.{model.__name__:<25} -> {type(ma).__name__}")

# URL HTTP real con superusuario (si existe)
su = U.objects.filter(is_superuser=True, is_active=True).first()
if su:
    c = Client(); c.force_login(su)
    urls_core = [
        "/admin/",
        "/admin/core/tecnicalectura/",
        "/admin/core/texto/",
        "/admin/core/ejerciciol ectura/",  # typo intencional, se ignora abajo
    ]
    # URLs reales derivadas de admin
    urls_core = ["/admin/"]
    for model in registered:
        if model._meta.app_label == "core":
            mn = model._meta.model_name
            urls_core.append(f"/admin/core/{mn}/")
    print(f"\n  URLs admin (HTTP real, superuser {su.username}):")
    for url in urls_core[:12]:
        try:
            r = c.get(url)
            ok = r.status_code in (200, 302)
            print(f"    [{'OK' if ok else 'FAIL'}] {url:<45} -> {r.status_code}")
            if not ok:
                FAILS.append(f"admin {url} -> {r.status_code}")
        except Exception as e:
            print(f"    [EXC] {url}: {e}")
            FAILS.append(f"admin {url} EXC: {e}")
else:
    print("  [WARN] Sin superusuario activo para probar URLs admin")
    WARN.append("Sin superusuario para probar admin URLs")

# ═══════════════════════════════════════════════════════════════
header("F", "TIMEZONE - naive datetimes en campos DateTimeField")
# ═══════════════════════════════════════════════════════════════
def count_naive(model, field_name):
    field = model._meta.get_field(field_name)
    if not isinstance(field, dj_models.DateTimeField):
        return None
    try:
        n = 0
        for val in model.objects.exclude(**{f"{field_name}__isnull": True}).values_list(field_name, flat=True):
            if val and timezone.is_naive(val):
                n += 1
        return n
    except Exception as e:
        return f"ERR: {e}"

total_naive = 0
for M, fields in [(safe_get("ProgresoUsuario"), ["completado_en", "ultima_actividad"]),
                   (safe_get("RespuestaLectura"), ["fecha"]),
                   (safe_get("ProgresoTecnicaLectura"), ["fecha_ultima_revision"]),
                   (safe_get("Respuesta"), ["fecha"]),
                   (safe_get("CertificacionObtenida"), ["fecha_obtencion"])]:
    if not M:
        continue
    for f in fields:
        try:
            M._meta.get_field(f)
        except Exception:
            continue
        n = count_naive(M, f)
        if isinstance(n, int) and n > 0:
            print(f"  [WARN] {M.__name__}.{f}: {n} naive")
            total_naive += n
            WARN.append(f"{M.__name__}.{f}: {n} naive")
        elif isinstance(n, int) and n == 0:
            print(f"  [OK]   {M.__name__}.{f}: 0 naive")

if total_naive == 0:
    OK.append("Sin naive datetimes")
else:
    print(f"\n  Total naive: {total_naive}")

# ═══════════════════════════════════════════════════════════════
header("G", "DASHBOARD - invariantes del onboarding")
# ═══════════════════════════════════════════════════════════════
from django.db import transaction

# G.1 Usuario temporal sin progreso -> debe ver hero
u_temp = None
try:
    u_temp = U.objects.create_user(username="__diag_render_temp__", password="x")
    c = Client(); c.force_login(u_temp)
    r = c.get("/estudiante/")
    html = r.content.decode("utf-8", errors="replace")
    hero_ok = "Empieza tu recorrido MCER" in html
    print(f"  __diag_render_temp__ (0 cursos): HTTP={r.status_code} hero={hero_ok}")
    if not hero_ok:
        FAILS.append("hero CTA NO aparece con 0 cursos")
    else:
        OK.append("hero CTA visible con 0 cursos")
finally:
    if u_temp:
        try:
            u_temp.delete()
            print(f"  [OK] temp user borrado")
        except Exception as e:
            print(f"  [WARN] no se pudo borrar temp user: {e}")

# G.2 Usuario con progreso (si existe) -> NO debe ver hero
u_pilot = U.objects.filter(username="est_pilot_001").first()
if u_pilot:
    c = Client(); c.force_login(u_pilot)
    r = c.get("/estudiante/")
    html = r.content.decode("utf-8", errors="replace")
    hero_no = "Empieza tu recorrido MCER" not in html
    metas = "Meta próxima:" in html
    print(f"  est_pilot_001 (con progreso): hero_oculto={hero_no} metas={metas}")
    if not hero_no:
        FAILS.append("hero aparece con cursos > 0")
    if not metas:
        WARN.append("metas NO aparecen en est_pilot_001")
    else:
        OK.append("metas visibles con progreso")
else:
    print(f"  [INFO] est_pilot_001 no existe (skip check hero oculto)")

# ═══════════════════════════════════════════════════════════════
header("H", "STATIC FILES")
# ═══════════════════════════════════════════════════════════════
if settings.STATIC_ROOT:
    from pathlib import Path
    sr = Path(settings.STATIC_ROOT)
    if sr.exists():
        n_files = sum(1 for _ in sr.rglob("*") if _.is_file())
        print(f"  STATIC_ROOT: {sr}")
        print(f"  Archivos:    {n_files}")
        if n_files == 0:
            FAILS.append("STATIC_ROOT existe pero vacio (falta collectstatic)")
        else:
            OK.append(f"STATIC_ROOT con {n_files} archivos")
    else:
        print(f"  [WARN] STATIC_ROOT no existe: {sr}")
        if not settings.DEBUG:
            FAILS.append("STATIC_ROOT no existe (falta collectstatic)")
        else:
            WARN.append("STATIC_ROOT no existe (ok en DEBUG)")
else:
    print("  [WARN] STATIC_ROOT no configurado")

# ═══════════════════════════════════════════════════════════════
header("I", "DEPLOY READINESS")
# ═══════════════════════════════════════════════════════════════
is_prod = not settings.DEBUG
print(f"  Modo: {'PRODUCCION' if is_prod else 'DESARROLLO'}")

checks_deploy = [
    ("DEBUG=False", not settings.DEBUG),
    ("ALLOWED_HOSTS poblado", bool(settings.ALLOWED_HOSTS) and "*" not in settings.ALLOWED_HOSTS or bool(settings.ALLOWED_HOSTS)),
    ("STATIC_ROOT configurado", bool(settings.STATIC_ROOT)),
    ("SECRET_KEY larga (>50)", len(settings.SECRET_KEY) > 50),
    ("DB con datos", total_users > 0),
    ("600 tecnicas", (TL.objects.count() == 600) if TL else False),
    ("B1=100", (TL.objects.filter(nivel_mcer="B1").count() == 100) if TL else False),
]
for label, passed in checks_deploy:
    print(f"  [{'OK' if passed else 'FAIL'}] {label}")

# ═══════════════════════════════════════════════════════════════
header("J", "VEREDICTO FINAL")
# ═══════════════════════════════════════════════════════════════
print(f"\n  OK:    {len(OK)}")
for o in OK:    print(f"    [OK]   {o}")
if INFO:
    print(f"\n  INFO:  {len(INFO)}")
    for i in INFO: print(f"    [INFO] {i}")
print(f"\n  WARN:  {len(WARN)}")
for w in WARN:  print(f"    [??]   {w}")
print(f"\n  FAILS: {len(FAILS)}")
for f in FAILS: print(f"    [!!]   {f}")

print()
if FAILS:
    print(f"  *** {len(FAILS)} fallo(s) — revisar arriba ***")
    print()
    print("  ACCIONES SUGERIDAS:")
    if not TL:
        print("    - Modelos MCER no existen: revisar INSTALLED_APPS")
    elif TL.objects.count() == 0:
        print("    - DB vacia: ejecutar 'python manage.py seed_content'")
    elif TL.objects.count() != 600:
        print(f"    - Tecnicas: {TL.objects.count()}/600. Revisar seed")
    if total_users == 0:
        print("    - Sin usuarios: ejecutar seed")
    if not settings.DEBUG and not settings.STATIC_ROOT:
        print("    - Render: falta STATIC_ROOT + collectstatic")
    sys.exit(1)
else:
    print("  *** Sin fallos bloqueantes. Deploy apto. ***")