"""
DIAGNOSTICO POST-FALLO-PILOT
Detecta el bug 'usuario' vs 'user' en scripts pilot y verifica el estado real.
Solo lectura. No modifica nada.
"""
import os, sys, re, subprocess
from pathlib import Path
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

OK, WARN, FAIL, ACCIONES = [], [], [], []
def ok(m):     OK.append(m);       print(f"  [OK]   {m}")
def warn(m):   WARN.append(m);     print(f"  [WARN] {m}")
def fail(m):   FAIL.append(m);     print(f"  [FAIL] {m}")
def accion(m): ACCIONES.append(m)

def header(n, title):
    print(); print("=" * 78); print(f"[{n}] {title}"); print("=" * 78)

def run_git(cmd):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=20)
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    except Exception as e:
        return -1, "", str(e)

# ══════════════════════════════════════════════════════════════════
# [1] Detectar bug 'usuario' vs 'user' en scripts pilot
# ══════════════════════════════════════════════════════════════════
header(1, "Detección de bug 'usuario' vs 'user' en scripts")

SCRIPTS_PILOT = [
    Path("scripts/_pilot_seed.py"),       # EL SOSPECHOSO
    Path("scripts/_pilot_full_test.py"),  # EL QUE FUNCIONA
    Path("scripts/_pilot_verify.py"),
    Path("scripts/_pilot_diag.py"),
]

for script in SCRIPTS_PILOT:
    if not script.exists():
        ok(f"{script.name}: no existe")
        continue

    contenido = script.read_text(encoding="utf-8", errors="replace")
    tiene_usuario = bool(re.search(r'\busuario\s*=', contenido))
    tiene_user    = bool(re.search(r'\buser\s*=', contenido))

    if tiene_usuario and script.name == "_pilot_seed.py":
        fail(f"{script.name}: usa 'usuario=' (FK real es 'user') → ROTO")
        accion(f"Borrar {script.name} (reemplazado por _pilot_full_test.py)")
    elif tiene_usuario:
        warn(f"{script.name}: contiene 'usuario=' (revisar)")
    elif script.name == "_pilot_full_test.py":
        ok(f"{script.name}: usa 'user=' (correcto)")
    elif script.name == "_pilot_seed.py":
        ok(f"{script.name}: sin 'usuario=' (inesperado, revisar)")
    else:
        ok(f"{script.name}: OK")

# ══════════════════════════════════════════════════════════════════
# [2] _pilot_full_test.py: MODE y detección de campos
# ══════════════════════════════════════════════════════════════════
header(2, "_pilot_full_test.py: MODE y campos")

ft = Path("scripts/_pilot_full_test.py")
if not ft.exists():
    fail("_pilot_full_test.py NO EXISTE — no se puede seedear")
    accion("Recrear _pilot_full_test.py")
else:
    contenido = ft.read_text(encoding="utf-8", errors="replace")
    m = re.search(r'^MODE\s*=\s*["\'](\w[\w-]*)["\']', contenido, re.MULTILINE)
    if m:
        mode = m.group(1)
        print(f"  MODE actual: {mode!r}")
        if mode == "full":
            ok("MODE = 'full' (correcto)")
        else:
            warn(f"MODE = '{mode}'")
            accion("Cambiar MODE a 'full' antes de ejecutar")
    else:
        fail("No se encontró 'MODE = ...'")

    # Verificar que detecta FK correctamente
    if "FK_USER" in contenido and "related_model == User" in contenido:
        ok("Detección dinámica de FK_USER presente")
    else:
        warn("No se detecta FK_USER dinámica")

# ══════════════════════════════════════════════════════════════════
# [3] Estado actual de BD (debe estar vacío tras cleanup)
# ══════════════════════════════════════════════════════════════════
header(3, "Estado actual de BD (post-cleanup)")

try:
    import django; django.setup()
    from django.contrib.auth import get_user_model
    User = get_user_model()

    try:
        from core.models_lectura import (
            CertificacionObtenida, ProgresoTexto, Texto, TecnicaLectura
        )
    except ImportError:
        from core.models import CertificacionObtenida
        from core.models_lectura import ProgresoTexto, Texto, TecnicaLectura

    n_admins = User.objects.filter(username__regex=r"^admin_pilot_\d+$").count()
    n_profs  = User.objects.filter(username__regex=r"^prof_pilot_\d+$").count()
    n_stus   = User.objects.filter(username__regex=r"^est_pilot_\d+$").count()
    n_pilot  = n_admins + n_profs + n_stus

    print(f"  Admins pilot:      {n_admins}/3")
    print(f"  Profesores pilot:  {n_profs}/9")
    print(f"  Estudiantes pilot: {n_stus}/96")
    print(f"  Total pilot:       {n_pilot}/108")

    if n_pilot == 0:
        ok("BD limpia de *_pilot_* (listo para re-seed)")
    elif n_pilot == 108:
        warn("108 pilot users YA existen (¿seed ya ejecutado?)")
        accion("Si quieres re-seed: cleanup primero")
    else:
        fail(f"Estado parcial: {n_pilot}/108")
        accion("Cleanup + re-seed con _pilot_full_test.py")

    # Certificados
    fk_user = next((f.name for f in CertificacionObtenida._meta.fields
                    if f.is_relation and f.related_model == User), None)
    if fk_user:
        n_certs = CertificacionObtenida.objects.filter(
            **{f"{fk_user}__username__regex": r"^est_pilot_\d+$"}
        ).count()
        print(f"  Certificados pilot: {n_certs}/45")
        if n_certs == 45:  ok("45 certificados pilot")
        elif n_certs == 0: ok("0 certificados (esperado tras cleanup)")
        else:              warn(f"Certificados: {n_certs}/45")

    # Progresos
    fk_user_pt = next((f.name for f in ProgresoTexto._meta.fields
                      if f.is_relation and f.related_model == User), None)
    if fk_user_pt:
        n_prog = ProgresoTexto.objects.filter(
            **{f"{fk_user_pt}__username__regex": r"^est_pilot_\d+$"}
        ).count()
        print(f"  Progresos pilot:    {n_prog}/135")
        if n_prog >= 135: ok(f"{n_prog} progresos pilot")
        elif n_prog == 0: ok("0 progresos (esperado tras cleanup)")
        else:             warn(f"Progresos: {n_prog}/135")

    # Contenido base
    print()
    print(f"  Textos:   {Texto.objects.count()} (esperado 36)")
    print(f"  Técnicas: {TecnicaLectura.objects.count()} (esperado 600)")
    if Texto.objects.count() == 36: ok("36 textos")
    if TecnicaLectura.objects.count() == 600: ok("600 técnicas")

except Exception as e:
    fail(f"Error BD: {e}")

# ══════════════════════════════════════════════════════════════════
# [4] Git status
# ══════════════════════════════════════════════════════════════════
header(4, "Git status")

code, out, _ = run_git("git status --porcelain")
if code == 0:
    if not out:
        ok("Working tree limpio")
    else:
        lineas = [l for l in out.split("\n") if l.strip()]
        print(f"  {len(lineas)} cambios pendientes:")
        for l in lineas[:20]: print(f"    {l}")

        hay_pilot_scripts = any("_pilot_" in l and ".py" in l for l in lineas)
        hay_docs_pilot    = any("PILOT_" in l for l in lineas)

        if hay_pilot_scripts:
            warn("Scripts _pilot_*.py sin commitear")
            accion("git add scripts/_pilot_*.py (solo los 3 que existen)")
        if hay_docs_pilot:
            warn("docs/PILOT_*.md sin commitear")
            accion("git add docs/PILOT_FULL_TEST.md docs/PILOT_VERIFICATION.md")

# ══════════════════════════════════════════════════════════════════
# [5] Tag v3.4.6
# ══════════════════════════════════════════════════════════════════
header(5, "Tag v3.4.6")

code, out, _ = run_git('git tag --list "v3.4.6*"')
tags = [l for l in out.split("\n") if l.strip()] if code == 0 else []
if "v3.4.6-lectura-pilot-seeded" in tags:
    ok("Tag v3.4.6-lectura-pilot-seeded existe")
else:
    fail("Tag v3.4.6-lectura-pilot-seeded NO existe")
    accion("Crear tag tras commit: git tag -a v3.4.6-lectura-pilot-seeded ...")

# ══════════════════════════════════════════════════════════════════
# [6] RESUMEN
# ══════════════════════════════════════════════════════════════════
header(6, "RESUMEN")

print()
print(f"  OK:   {len(OK)}")
print(f"  WARN: {len(WARN)}")
print(f"  FAIL: {len(FAIL)}")

if FAIL:
    print("\n  *** FAILURES ***")
    for f in FAIL: print(f"    [FAIL] {f}")
if WARN:
    print("\n  *** WARNINGS ***")
    for w in WARN: print(f"    [WARN] {w}")
if ACCIONES:
    print("\n  *** ACCIONES (en orden) ***")
    for i, a in enumerate(ACCIONES, 1):
        print(f"    {i}. {a}")

print()
print("=" * 78)
if FAIL:
    print("*** VEREDICTO: HAY FALLOS — seguir ACCIONES ***")
    sys.exit(1)
elif WARN:
    print("*** VEREDICTO: REVISAR WARNINGS ***")
    sys.exit(0)
else:
    print("*** VEREDICTO: OK ***")
    sys.exit(0)