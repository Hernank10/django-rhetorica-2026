"""Audit C1 desinformacion (cuerpo + ejercicios)."""
import os, sys
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()
from core.models_lectura import Texto

t = Texto.objects.filter(titulo__startswith="Desinfo").first()
if not t:
    print("[FAIL] No encontrado")
    sys.exit(1)

# Concatenar cuerpo + ejercicios
contenido = t.cuerpo or ""
for ej in t.ejercicios.all():
    contenido += " " + (ej.enunciado or "")
    if isinstance(ej.payload, dict):
        for o in ej.payload.get("opciones", []):
            contenido += " " + str(o)

MAL = ["como detectar", "criticamente", "Deberiamos", "mediatica",
       "cientifica", "cientifico", "hipocresia", "dicotomia",
       "estadistica", "estadistico", "graficos", "grafico",
       "enganosos", "explicitamente", "algoritmico", "camaras",
       "capitan", "jovenes", "logicamente", "eticamente",
       "metodologia", "mayoria", "antiguedad", "calculo", "logica",
       "que premisa", "que falacia", "que manipulacion", "que hace",
       "que revela", "que define"]

BIEN = ["cómo detectar", "críticamente", "Deberíamos", "mediática",
        "científica", "científico", "hipocresía", "dicotomía",
        "estadística", "estadístico", "gráficos", "gráfico",
        "engañosos", "explícitamente", "algorítmico", "cámaras",
        "capitán", "jóvenes", "lógicamente", "éticamente",
        "metodología", "mayoría", "antigüedad", "cálculo", "lógica",
        "qué premisa", "qué falacia", "qué manipulación", "qué hace",
        "qué revela", "qué define"]

print(f"Titulo: {t.titulo}")
print(f"Contenido total: {len(contenido)} chars (cuerpo + {t.ejercicios.count()} ejercicios)")
print()

mal_ok = 0
for w in MAL:
    if w in contenido:
        print(f"  [MAL] '{w}'")
    else:
        mal_ok += 1

bien_ok = 0
for w in BIEN:
    if w in contenido:
        bien_ok += 1
    else:
        print(f"  [FALTA] '{w}'")

print(f"MAL: {mal_ok}/{len(MAL)} corregidas")
print(f"BIEN: {bien_ok}/{len(BIEN)} presentes")
if mal_ok == len(MAL) and bien_ok == len(BIEN):
    print("  [OK] *** C1 DESINFORMACION COMPLETO (cuerpo + ejercicios) ***")