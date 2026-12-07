"""_diag_logros_26.py - Por que 26 en vez de 6 + donde esta el filtro"""
import sys, re, subprocess
from pathlib import Path

cwd = Path.cwd()
TPL = cwd / "core" / "templates" / "core" / "estudiante" / "mis_logros.html"

print("=" * 78)
print("DIAGNOSTICO: por que 26 logros + donde esta el (10 -> 900)")
print("=" * 78)

txt = TPL.read_bytes().decode("utf-8")

print("\n[1] Bucle for en mis_logros.html\n")
for m in re.finditer(r'{%\s*for\s+\w+\s+in\s+[^%]+%}', txt):
    line_no = txt[:m.start()].count('\n') + 1
    print(f"  L{line_no}: {m.group(0)}")

print("\n[2] (10 -> 900) y variantes\n")
for pat in [r'10\s*→\s*900', r'10\s*→\s*\d+', r'otorga puntos', r'10-15']:
    for m in re.finditer(r'.{0,40}' + pat + r'.{0,40}', txt):
        ctx = m.group(0).replace('\r', '\\r').replace('\n', '\\n')[:150]
        print(f"  {ctx!r}")

print("\n[3] Contadores en template\n")
for pat in [r'\{\{\s*\w*logros?\w*[^}]*\}\}', r'Por desbloquear', r'Por obtener']:
    for m in re.finditer(r'.{0,50}' + pat + r'.{0,80}', txt):
        ctx = m.group(0).replace('\r', '\\r').replace('\n', '\\n')[:180]
        print(f"  {ctx!r}")
        break

print("\n[4] Vista /estudiante/logros/ - buscar 'logros' en views_estudiante.py\n")
v = cwd / "core" / "views_estudiante.py"
if v.exists():
    vt = v.read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(r'def\s+(\w*logro\w*)\s*\([^)]*\):', vt):
        start = m.start()
        end = vt.find('\ndef ', m.end())
        if end == -1: end = len(vt)
        body = vt[start:end]
        line_no = vt[:start].count(chr(10)) + 1
        print(f"\n  --- {m.group(1)} (L~{line_no}) ---")
        for line in body.split('\n')[:50]:
            if any(x in line for x in ['logro', 'Logro', 'filter', 'order_by', 'context', 'render']):
                print(f"    {line}")

print("\n[5] Tipos de logro en DB\n")
try:
    import os
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
    sys.path.insert(0, ".")
    import django; django.setup()
    from core.models import Logro
    from collections import Counter
    cnt = Counter(Logro.objects.values_list('tipo', flat=True))
    print(f"  Total: {Logro.objects.count()}")
    print(f"  Tipos:")
    for tipo, n in cnt.most_common():
        print(f"    tipo={tipo!r}: {n} logros")
    print(f"\n  Categorias requeridas:")
    cats = Counter(Logro.objects.values_list('categoria_requerida', flat=True))
    for cat, n in cats.most_common():
        print(f"    categoria_requerida={cat!r}: {n}")
except Exception as e:
    print(f"  [SKIP] {e}")

print("\n[6] Git log ultimos 5 commits\n")
try:
    r = subprocess.run(["git", "log", "--oneline", "-5"], capture_output=True, text=True, cwd=str(cwd))
    for line in r.stdout.strip().split('\n'):
        print(f"  {line}")
except Exception as e:
    print(f"  [SKIP] {e}")