"""_diag_certificados_p2.py - NIVEL_CHOICES, vista, dependencias"""
import sys, re
from pathlib import Path

cwd = Path.cwd()

print("=" * 78)
print("DIAGNOSTICO p2: certificados")
print("=" * 78)

# [1] NIVEL_CHOICES completo
print("\n[1] Certificacion.NIVEL_CHOICES (models.py L104-124)\n")
models = (cwd / "core" / "models.py").read_text(encoding="utf-8")
lines = models.split('\n')
for i in range(103, min(126, len(lines))):
    print(f"  L{i+1:>3}: {lines[i]}")

# [2] Vista mis_certificados
print("\n[2] Vista mis_certificados (views_estudiante.py L326-360)\n")
views = (cwd / "core" / "views_estudiante.py").read_text(encoding="utf-8")
vlines = views.split('\n')
# Encontrar la funcion
for i, line in enumerate(vlines):
    if line.strip().startswith("def mis_certificados"):
        for j in range(i, min(i+35, len(vlines))):
            print(f"  L{j+1:>3}: {vlines[j]}")
        break

# [3] DB: dependencias + datos
print("\n[3] DB: dependencias CertificacionObtenida + datos\n")
try:
    import os
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
    sys.path.insert(0, ".")
    import django; django.setup()
    from core.models import Certificacion, CertificacionObtenida
    from collections import Counter

    print(f"  Certificacion total: {Certificacion.objects.count()}")
    print(f"  CertificacionObtenida total: {CertificacionObtenida.objects.count()}")

    # Distribucion por nivel
    print(f"\n  Distribucion por nivel:")
    for nivel, n in Counter(Certificacion.objects.values_list('nivel', flat=True)).most_common():
        print(f"    nivel={nivel!r}: {n}")

    # Dependencias
    print(f"\n  Dependencias:")
    dep_basura = CertificacionObtenida.objects.filter(
        certificacion__nombre__regex=r'^Certificación \d+$'
    ).count()
    dep_legitimas = CertificacionObtenida.objects.exclude(
        certificacion__nombre__regex=r'^Certificación \d+$'
    ).count()
    print(f"    Obtenidas apuntando a los 45 basura: {dep_basura}")
    print(f"    Obtenidas apuntando a legitimas:     {dep_legitimas}")

    # Descripciones con 'basico' (minúscula sin tilde)
    print(f"\n  Descripciones con 'basico' (sin tilde):")
    for c in Certificacion.objects.filter(descripcion__contains='basico'):
        print(f"    id={c.id}  {c.descripcion!r}")

    # Niveles vacios
    print(f"\n  Certificaciones con nivel vacio:")
    for c in Certificacion.objects.filter(nivel=''):
        print(f"    id={c.id}  nombre={c.nombre!r}  descripcion={c.descripcion[:60]!r}")

    # Campos del modelo
    print(f"\n  Campos de Certificacion:")
    for f in Certificacion._meta.fields:
        print(f"    {f.name}: {f.__class__.__name__}")

except Exception as e:
    print(f"  [SKIP] {e}")