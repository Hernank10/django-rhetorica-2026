"""_diag_audit_vars.py - Que variable pasa la vista para cada template con hallazgo"""
import sys, re, os
from pathlib import Path

cwd = Path.cwd()

TEMPLATES = [
    ("core/templates/core/dashboard_estudiante.html",  "dashboard_estudiante"),
    ("core/templates/core/tecnicas.html",              "tecnicas"),
    ("core/templates/core/estudiante/mis_evaluaciones.html", "mis_evaluaciones"),
    ("core/templates/core/estudiante/dashboard.html",  "estudiante_dashboard"),
]

# Buscar en views_*.py el render() de cada uno
VIEWS_FILES = list(cwd.glob("core/views*.py"))

print("=" * 78)
print("DIAG: contexto que pasa la vista para cada template con tildes")
print("=" * 78)

for relpath, label in TEMPLATES:
    print(f"\n[{label}] {relpath}")
    # Buscar el nombre del archivo en las vistas
    fname = Path(relpath).name
    for v in VIEWS_FILES:
        content = v.read_text(encoding="utf-8", errors="replace")
        # Buscar render(request, "...", { ... }) cerca del fname
        for m in re.finditer(r'render\([^,]+,\s*["\'][^"\']*' + re.escape(fname) + r'["\'][^)]*\)', content, re.DOTALL):
            line_no = content[:m.start()].count('\n') + 1
            print(f"  {v.name}:{line_no}")
            # Extraer el dict (todo lo que está entre { y })
            match = m.group(0)
            # Buscar claves de contexto
            claves = re.findall(r'"(\w+)":\s*', match)
            if claves:
                print(f"    claves: {claves}")
                # Mostrar las que tienen tilde
                con_tilde = [c for c in claves if re.search(r'[áéíóúñ]', c)]
                if con_tilde:
                    print(f"    [WARN] claves con tilde: {con_tilde}")
                else:
                    print(f"    [OK] todas las claves son ASCII (sin tildes)")
            else:
                print(f"    (no se pudo extraer dict, mostrar 300 chars del contexto)")
                print(f"    {match[:300]}")

# Diag especifico para 'maestria'
print("\n" + "=" * 78)
print("DIAG: TecnicaGramatical.nivel + 'maestria'")
print("=" * 78)
try:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
    sys.path.insert(0, ".")
    import django; django.setup()
    from core.models_gramatica import TecnicaGramatical
    from collections import Counter

    # NIVELES definidos
    field = TecnicaGramatical._meta.get_field("nivel")
    choices = [c[0] for c in (field.choices or [])]
    print(f"\nChoices definidos: {choices}")

    # Valores reales en DB
    valores_db = Counter(TecnicaGramatical.objects.values_list("nivel", flat=True))
    print(f"\nValores reales en DB:")
    for nivel, n in valores_db.most_common():
        marker = "" if nivel in choices else " ⚠️ NO EN CHOICES"
        print(f"  nivel={nivel!r}: {n} técnicas{marker}")
except Exception as e:
    print(f"  [SKIP] {e}")