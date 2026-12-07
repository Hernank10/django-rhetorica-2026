"""_fix_certificados_db.py - UPDATE de descripcion + nivel en Certificacion"""
import sys, os
from pathlib import Path

APPLY = "--apply" in sys.argv
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()

from core.models import Certificacion

print(f"FIX certificados DB  [{'APPLY' if APPLY else 'DRY-RUN'}]")
print("=" * 78)

cambios = 0

# [1] id=55: mojibake + nivel vacio
c = Certificacion.objects.filter(id=55).first()
if c:
    print(f"\nid=55 ({c.nombre!r}):")
    if "MÃ³dulo" in c.descripcion:
        print(f"  [DB-01] descripcion: 'MÃ³dulo...' -> 'Módulo...'")
        if APPLY:
            c.descripcion = c.descripcion.replace("MÃ³dulo", "Módulo")
        cambios += 1
    else:
        print(f"  [DB-01] 0x (no matchea)")
    if c.nivel == '':
        print(f"  [DB-02] nivel: '' -> 'basico'")
        if APPLY:
            c.nivel = "basico"
        cambios += 1
    else:
        print(f"  [DB-02] nivel ya es {c.nivel!r}")
    if APPLY and cambios:
        c.save()
else:
    print("\n[WARN] id=55 no existe")

# [2] id=5: 'Certificación basico' -> 'básico'
c = Certificacion.objects.filter(id=5).first()
if c:
    print(f"\nid=5 ({c.nombre!r}):")
    if "Certificación basico" in c.descripcion:
        print(f"  [DB-03] descripcion: '...basico...' -> '...básico...'")
        if APPLY:
            c.descripcion = c.descripcion.replace("Certificación basico", "Certificación básico")
            c.save()
        cambios += 1
    else:
        print(f"  [DB-03] 0x (no matchea)")

print()
if not APPLY:
    print(f"[DRY-RUN] {cambios} cambios se aplicarian. Usa --apply.")
else:
    print(f"[APPLY] {cambios} cambios en DB")

# Verificar
print(f"\n[VERIFY]")
c55 = Certificacion.objects.filter(id=55).first()
c5 = Certificacion.objects.filter(id=5).first()
if c55:
    print(f"  id=55 descripcion: {c55.descripcion!r}")
    print(f"  id=55 nivel:       {c55.nivel!r}")
    print(f"  id=55 display:     {c55.get_nivel_display()!r}")
if c5:
    print(f"  id=5  descripcion: {c5.descripcion!r}")