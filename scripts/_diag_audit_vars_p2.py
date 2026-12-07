"""_diag_audit_vars_p2.py - Contexto exacto de las 4 vistas con hallazgos"""
import sys, re, os
from pathlib import Path

cwd = Path.cwd()

print("=" * 78)
print("DIAG p2: contexto de las 4 vistas + modelo de c.ultimo")
print("=" * 78)

# [1] views.py — dashboard_estudiante y tecnicas
print("\n[1] core/views.py — contexto de dashboard_estudiante (L102) y tecnicas (L81)\n")
views_py = (cwd / "core" / "views.py").read_text(encoding="utf-8")
lines = views_py.split("\n")

# Mostrar 30 lineas antes de la 81 (tecnicas) y antes de la 102 (dashboard)
for target_line, label in [(81, "tecnicas"), (102, "dashboard_estudiante")]:
    print(f"  --- {label} (L{target_line}) ---")
    start = max(0, target_line - 30)
    for i in range(start, min(target_line + 3, len(lines))):
        marker = " >>>" if i == target_line - 1 else "    "
        print(f"  {marker} L{i+1}: {lines[i]}")

# [2] views_estudiante.py — dashboard (L216) y mis_evaluaciones (L286)
print("\n[2] core/views_estudiante.py — dashboard (L216) y mis_evaluaciones (L286)\n")
ve = (cwd / "core" / "views_estudiante.py").read_text(encoding="utf-8")
vlines = ve.split("\n")

for target_line, label in [(216, "dashboard_estudiante"), (286, "mis_evaluaciones")]:
    print(f"  --- {label} (L{target_line}) ---")
    start = max(0, target_line - 35)
    for i in range(start, min(target_line + 3, len(vlines))):
        marker = " >>>" if i == target_line - 1 else "    "
        print(f"  {marker} L{i+1}: {vlines[i]}")

# [3] Modelos: que objeto es 'c' en mis_evaluaciones y 'cert' en dashboard
print("\n[3] Modelos: campos de objetos 'c' y 'cert'\n")
try:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
    sys.path.insert(0, ".")
    import django; django.setup()
    from django.apps import apps

    # Modelos que podrian estar detras de 'c' (evaluaciones completadas)
    for nombre in ["EvaluacionRedaccion", "Evaluacion", "ProgresoEvaluacion",
                   "EvaluacionCompletada", "ResultadoEvaluacion"]:
        try:
            M = apps.get_model("core", nombre)
            if M:
                print(f"  Modelo {nombre}:")
                for f in M._meta.fields:
                    if "ult" in f.name.lower() or "fecha" in f.name.lower() or "intento" in f.name.lower():
                        print(f"    >>> {f.name}: {f.__class__.__name__}")
                # Buscar tambien campos con tilde (raros)
                for f in M._meta.fields:
                    if re.search(r"[áéíóúñ]", f.name):
                        print(f"    ⚠️ CON TILDE: {f.name}")
        except LookupError:
            pass

    # Modelo CertificacionObtenida
    print(f"\n  Modelo CertificacionObtenida:")
    try:
        CO = apps.get_model("core", "CertificacionObtenida")
        for f in CO._meta.fields:
            print(f"    {f.name}: {f.__class__.__name__}")
    except LookupError:
        print("    [WARN] No existe")

    # Modelo TecnicaLinguistica (para 'tecnica' en tecnicas.html)
    print(f"\n  Modelo TecnicaLinguistica (probable para tecnicas.html):")
    try:
        TL = apps.get_model("core", "TecnicaLinguistica")
        for f in TL._meta.fields:
            print(f"    {f.name}: {f.__class__.__name__}")
    except LookupError:
        print("    [WARN] No existe")
except Exception as e:
    print(f"  [SKIP] {e}")