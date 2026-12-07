"""_delete_63.py - Borra las 45 certificaciones basura"""
import sys, os
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

from core.models import Certificacion, CertificacionObtenida
import re

qs = Certificacion.objects.filter(nombre__regex=r"^Certificación [0-9]+$")
deps = CertificacionObtenida.objects.filter(certificacion__in=qs).count()

if deps > 0:
    print(f"[ABORT] {deps} dependencias. No se borra nada.")
else:
    n = qs.count()
    qs.delete()
    print(f"[OK] Borradas {n} certificaciones basura")
    print(f"     Quedan: {Certificacion.objects.count()} legitimas")