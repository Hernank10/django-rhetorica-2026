"""_diag_mcer_completo.py - Verifica A1,A2,B1,B2,C1,C2 en flashcards_lectura"""
import sys, re, os
from pathlib import Path

cwd = Path.cwd()
TPL = cwd / "core" / "templates" / "core" / "lectura" / "flashcards_lectura.html"
txt = TPL.read_bytes().decode("utf-8")

print("=" * 78)
print("DIAG: MCER completo en flashcards_lectura.html")
print("=" * 78)

MCER = ["A1", "A2", "B1", "B2", "C1", "C2"]

# [1] Opciones del select de nivel
print("\n[1] <option> con niveles MCER en el template\n")
for m in re.finditer(r'<option[^>]*>([^<]*)</option>', txt):
    opt = m.group(1).strip()
    if any(n in opt for n in MCER) or opt in ("Todos los niveles", "Todos"):
        line_no = txt[:m.start()].count('\n') + 1
        print(f"  L{line_no}: <option>{opt}</option>")

print("\n[1b] Niveles presentes (en <option>):")
for nivel in MCER:
    # Buscar '>A1<', '>A1 </', 'A1<' etc
    pat = rf'>\s*{nivel}\s*<'
    presente = bool(re.search(pat, txt))
    print(f"  {nivel}: {'✓' if presente else '❌ FALTA'}")

# [2] Links/botones con nivel
print("\n[2] Links/botones con ?nivel=X\n")
for m in re.finditer(r'href="[^"]*nivel=([A-Z0-9]{2})[^"]*"', txt):
    line_no = txt[:m.start()].count('\n') + 1
    print(f"  L{line_no}: {m.group(0)[:70]}")
    # Qué nivel

niveles_links = set(re.findall(r'nivel=([A-Z0-9]{2})', txt))
print(f"\n  Niveles en links: {sorted(niveles_links)}")
for nivel in MCER:
    print(f"  {nivel} en algún link: {'✓' if nivel in niveles_links else '❌'}")

# [3] Lo que pasa la vista: nivel actual
print("\n[3] Variables {{ nivel }} y {{ proceso }} usadas\n")
for pat in [r'\{\{\s*nivel[^}]*\}\}', r'\{\{\s*proceso[^}]*\}\}']:
    for m in re.finditer(pat, txt):
        line_no = txt[:m.start()].count('\n') + 1
        print(f"  L{line_no}: {m.group(0)}")

# [4] Datos en DB por nivel
print("\n[4] Técnicas por nivel en DB\n")
try:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
    sys.path.insert(0, ".")
    import django; django.setup()
    from core.models_lectura import TecnicaLectura
    from collections import Counter
    cnt = Counter(TecnicaLectura.objects.values_list('nivel_mcer', flat=True))
    for nivel in MCER:
        n = cnt.get(nivel, 0)
        print(f"  {nivel}: {n} técnicas {'⚠️' if n == 0 else '✓'}")

    # ¿Existe el choice en el modelo?
    try:
        field = TecnicaLectura._meta.get_field('nivel_mcer')
        choices = field.choices or []
        print(f"\n  NIVELES choices en modelo: {len(choices)}")
        for c in choices:
            print(f"    {c}")
    except Exception as e:
        print(f"  [SKIP] {e}")
except Exception as e:
    print(f"  [SKIP] {e}")

# [5] View: cómo interpreta el nivel
print("\n[5] View: manejo del parámetro nivel\n")
views = (cwd / "core" / "views_lectura.py").read_text(encoding="utf-8")
for m in re.finditer(r'nivel\s*=\s*request\.GET[^\n]+', views):
    line_no = views[:m.start()].count('\n') + 1
    print(f"  L{line_no}: {m.group(0).strip()}")