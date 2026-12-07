"""_dry_63.py - Dry-run: cuantas certificaciones basura hay y si son seguras de borrar"""
import sys, os
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

from core.models import Certificacion, CertificacionObtenida
import re

qs = Certificacion.objects.filter(nombre__regex=r"^Certificación [0-9]+$")
print(f"Basura a borrar: {qs.count()}")
print()
print("Primeras 5:")
for c in qs[:5]:
    print(f"  id={c.id}  {c.nombre!r}  nivel={c.nivel!r}")

deps = CertificacionObtenida.objects.filter(certificacion__in=qs).count()
print(f"\nDependencias (CertificacionObtenida): {deps}")

legit = Certificacion.objects.exclude(nombre__regex=r"^Certificación [0-9]+$")
print(f"\nLegitimas que se conservan: {legit.count()}")
for c in legit[:10]:
    print(f"  id={c.id}  {c.nombre!r}")

print()
if deps > 0:
    print(f"[ABORT] {deps} dependencias — NO ejecutar delete")
else:
    print(f"[OK] Seguro borrar las {qs.count()} basuras")