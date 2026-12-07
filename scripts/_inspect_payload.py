"""_inspect_payload.py - Lee el JSON schema real de EjercicioLectura.payload."""
import os, sys, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))

if "DJANGO_SETTINGS_MODULE" not in os.environ:
    for cand in ("django_retorica.settings.dev",
                 "django_retorica.settings.production",
                 "django_retorica.settings"):
        try:
            __import__(cand)
            os.environ["DJANGO_SETTINGS_MODULE"] = cand
            break
        except ImportError:
            continue

import django
django.setup()
from django.apps import apps

EJ = apps.get_model("core", "EjercicioLectura")
TL = apps.get_model("core", "TecnicaLectura")

a1_ids = list(TL.objects.filter(nivel_mcer="A1").values_list("id", flat=True))

print("\n" + "=" * 78)
print("MUESTRA: 3 ejercicios A1 (payload crudo)")
print("=" * 78)
qs = EJ.objects.filter(tecnica_id__in=a1_ids).select_related("tecnica").order_by("id")[:3]
for ej in qs:
    print(f"\n  --- id={ej.id}  tecnica={ej.tecnica.numero}  orden={ej.orden} ---")
    print(f"  tipo:      {ej.tipo}")
    print(f"  texto_id:  {ej.texto_id}")
    print(f"  enunciado: {ej.enunciado[:120]!r}")
    print(f"  payload:   {json.dumps(ej.payload, indent=4, ensure_ascii=False)}")

print("\n" + "=" * 78)
print("CLAVES DEL PAYLOAD (union de todos los ejercicios)")
print("=" * 78)
claves = {}
for ej in EJ.objects.all().values_list("payload", flat=True):
    if isinstance(ej, dict):
        for k in ej.keys():
            claves[k] = claves.get(k, 0) + 1
for k, n in sorted(claves.items(), key=lambda x: -x[1]):
    print(f"  {k:<30} aparece en {n} ejercicios")

# ¿todos los payload tienen las mismas claves?
print("\n" + "=" * 78)
print("ESTRUCTURA POR TIPO")
print("=" * 78)
for tipo in EJ.objects.values_list("tipo", flat=True).distinct():
    qs = EJ.objects.filter(tipo=tipo)
    print(f"\n  tipo={tipo!r}  ({qs.count()} ejercicios)")
    if qs.exists():
        p = qs.first().payload
        if isinstance(p, dict):
            print(f"    claves: {sorted(p.keys())}")

# ¿cuántos ejercicios A1 tienen texto asignado?
n_con_texto = EJ.objects.filter(tecnica_id__in=a1_ids).exclude(texto__isnull=True).count()
n_sin_texto = EJ.objects.filter(tecnica_id__in=a1_ids, texto__isnull=True).count()
print(f"\n  A1 con texto:  {n_con_texto}")
print(f"  A1 sin texto:  {n_sin_texto}")