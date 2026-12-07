"""_diag_flashcards_p3.py - Por que el '#' esta vacio en /lectura/flashcards/"""
import sys, re, os
from pathlib import Path

cwd = Path.cwd()
TPL = cwd / "core" / "templates" / "core" / "lectura" / "flashcards_lectura.html"

print("=" * 78)
print("DIAG p3: por que el '#' está vacío en el heading")
print("=" * 78)

# [1] Template: qué hay alrededor de '#'
txt = TPL.read_bytes().decode("utf-8")
print("\n[1] Template: contexto alrededor de 'Práctica esta técnica'\n")
idx = txt.find("Práctica esta técnica")
if idx == -1:
    idx = txt.find("Práctica esta")
if idx > 0:
    start = max(0, idx - 1200)
    print(txt[start:idx+50].replace('\r', '\\r'))

print("\n[1b] Todas las apariciones de 'tecnica.' en el template\n")
for m in re.finditer(r'\{\{\s*tecnica\.(\w+)', txt):
    line_no = txt[:m.start()].count('\n') + 1
    print(f"  L{line_no}: {{{{ tecnica.{m.group(1)} }}}}")

print("\n[1c] Todas las apariciones de '{{ tecnica }}' o similar\n")
for m in re.finditer(r'\{\{\s*(tec\.?\w*|tecnica\w*)\s*[|}]', txt):
    line_no = txt[:m.start()].count('\n') + 1
    print(f"  L{line_no}: ...{txt[m.start():m.start()+60]}...")

# [2] DB: primera técnica pendiente
print("\n[2] Primera técnica pendiente (A1, sin proceso)\n")
try:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
    sys.path.insert(0, ".")
    import django; django.setup()
    from core.models_lectura import TecnicaLectura, ProgresoTecnicaLectura
    from django.utils import timezone
    from django.contrib.auth import get_user_model
    from django.test import Client

    qs = TecnicaLectura.objects.filter(nivel_mcer="A1").order_by("numero")
    print(f"Total A1: {qs.count()}")
    if qs.count() > 0:
        first = qs.first()
        print(f"Primera técnica: id={first.id} numero={first.numero!r} codigo={getattr(first, 'codigo', 'N/A')!r}")
        print(f"Campos del modelo:")
        for f in first._meta.fields:
            print(f"  {f.name}: {getattr(first, f.name)!r}")

    # Simular la vista
    U = get_user_model()
    u, _ = U.objects.get_or_create(username="diag_p3", defaults={"is_active": True})
    u.set_password("T1234!"); u.save()
    try:
        c = Client(); c.login(username="diag_p3", password="T1234!")
        r = c.get("/lectura/flashcards/?nivel=A1")
        html = r.content.decode("utf-8", errors="replace")
        print(f"\n  status con ?nivel=A1: {r.status_code}")
        # Buscar el heading del número
        for pat in [r'<h\d[^>]*>#?(\d*)</h\d>', r'#\s*(\d+)\s*<', r'>\s*#(\d*)\s*<']:
            for m in re.finditer(pat, html):
                print(f"  heading match: {m.group(0)!r}")
    finally:
        u.delete()

    # Simular pendientes
    hoy = timezone.now().date()
    progresos = {
        p.tecnica_id: p
        for p in ProgresoTecnicaLectura.objects.filter(usuario_id=1, tecnica__in=qs)
    }
    pendientes = []
    for tec in qs:
        prog = progresos.get(tec.id)
        if prog is None or prog.proxima_revision is None or prog.proxima_revision <= hoy:
            pendientes.append((tec, prog))
    print(f"\n  pendientes: {len(pendientes)}")
    if pendientes:
        tec0, prog0 = pendientes[0]
        print(f"  pendientes[0]: numero={tec0.numero!r}, id={tec0.id}, nivel={tec0.nivel_mcer}, proceso={tec0.proceso}")
    else:
        print(f"  [WARN] pendientes vacío → no se renderiza tarjeta")
except Exception as e:
    import traceback; traceback.print_exc()

# [3] Git: ver el template original antes de los fixes
print("\n[3] ¿El '#' estaba antes en el template?")
import subprocess
r = subprocess.run(['git', 'show', '9db6a2a~1:core/templates/core/lectura/flashcards_lectura.html'],
                    capture_output=True, text=True, cwd=str(cwd))
if r.returncode == 0:
    old_txt = r.stdout
    for pat in ['#15', '#{{', 'tecnica.numero', 'tec.numero', '<h1>', '<h2>']:
        if pat in old_txt:
            idx = old_txt.find(pat)
            print(f"  [BEFORE] '{pat}' → ...{old_txt[max(0,idx-80):idx+120]!r}...")
else:
    print(f"  [WARN] No se pudo recuperar versión antigua: {r.stderr}")