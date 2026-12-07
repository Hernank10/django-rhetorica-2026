"""_flashcard_migration.py - Dry-run: diagnostico y plan para Flashcard.nivel_mcer.

Modo read-only. NO aplica migracion. Genera plan de backfill.

Uso:
    python scripts/_flashcard_migration.py
    python scripts/_flashcard_migration.py --csv docs/plan_flashcards.csv
"""
import os, sys, argparse, csv
from pathlib import Path
from collections import Counter

parser = argparse.ArgumentParser()
parser.add_argument("--csv", default=None)
args, _ = parser.parse_known_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
if "DJANGO_SETTINGS_MODULE" not in os.environ:
    os.environ["DJANGO_SETTINGS_MODULE"] = "django_retorica.settings.dev"
import django
django.setup()

from django.apps import apps

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

FC = apps.get_model("core", "Flashcard")
TL = apps.get_model("core", "TecnicaLectura")

header("A", "Estado actual de Flashcard")
total = FC.objects.count()
print(f"  Total flashcards: {total}")

by_tipo = Counter(FC.objects.exclude(tipo="").values_list("tipo", flat=True))
by_cat = Counter(FC.objects.exclude(categoria_gramatical="").values_list("categoria_gramatical", flat=True))
by_idioma = Counter(FC.objects.exclude(idioma="").values_list("idioma", flat=True))

print(f"\n  Por tipo:               {dict(by_tipo)}")
print(f"  Por categoria_gramatical: {dict(by_cat)}")
print(f"  Por idioma:             {dict(by_idioma)}")

header("B", "¿Flashcard tiene FK a TecnicaLectura?")
try:
    f = FC._meta.get_field("tecnica")
    print(f"  [OK] FK 'tecnica' existe -> {f.related_model.__name__}")
    tiene_fk = True
except Exception:
    print(f"  [MISS] FK 'tecnica' NO existe. Habria que añadirla con migracion.")
    tiene_fk = False

header("C", "Campos de backfill posibles")
campos = [f.name for f in FC._meta.get_fields() if hasattr(f, "name")]
print(f"  Campos disponibles: {campos}")

# fuente_id: IntegerField — ¿apunta a algo?
src = FC.objects.exclude(fuente_id__isnull=True).exclude(fuente_id=0)
n_src = src.count()
print(f"\n  fuente_id no nulo/no 0: {n_src}/{total}")
if n_src > 0:
    ids = list(src.values_list("fuente_id", flat=True)[:5])
    print(f"  Primeros fuente_id:    {ids}")
    # Verificar si coinciden con TecnicaLectura.id
    matches = TL.objects.filter(id__in=ids).count()
    print(f"  ¿Coinciden con TecnicaLectura.id? {matches}/{len(ids)}")
else:
    print(f"  [WARN] fuente_id vacio — no sirve para backfill directo")

# categoria_gramatical -> proceso?
print(f"\n  categoria_gramatical -> ¿mapea a TecnicaLectura.proceso?")
for cat, n in by_cat.most_common(5):
    matches = TL.objects.filter(proceso__icontains=cat).count()
    print(f"    {cat!r:<20} -> {matches} tecnicas con proceso ~={cat!r}")

header("D", "Plan de migracion (pasos)")
print("  1. Anadir a Flashcard:")
print("       tecnica = models.ForeignKey('TecnicaLectura', on_delete=models.SET_NULL,")
print("                                    null=True, blank=True, related_name='flashcards')")
print("       nivel_mcer = models.CharField(max_length=2, blank=True, choices=MCER_CHOICES)")
print("  2. python manage.py makemigrations && python manage.py migrate")
print("  3. Backfill (heuristica):")
print("       a) Si fuente_id mapea -> TecnicaLectura.id, asignar esa tecnica")
print("       b) Si categoria_gramatical matchea proceso, asignar tecnica representativa")
print("       c) Si nada, dejar null y clasificar a mano en admin")
print("  4. Verificar cobertura: Flashcard.objects.filter(nivel_mcer='A1').count()")
print("  5. Modificar vista /lectura/flashcards/ para filtrar por user.nivel_mcer")

header("E", "Plan de backfill (dry-run)")
if tiene_fk:
    print("  FK ya existe. Se puede backfillear directo.")
else:
    print("  FK no existe. Requiere migracion primero.")

# Generar plan de backfill sugerido
plan = []
for fc in FC.objects.all()[:50]:
    tecnica_id = None
    razon = "sin_backfill"
    if fc.fuente_id and fc.fuente_id in set(TL.objects.values_list("id", flat=True)):
        tecnica_id = fc.fuente_id
        razon = "fuente_id_match"
    elif fc.categoria_gramatical:
        matches = list(TL.objects.filter(proceso__icontains=fc.categoria_gramatical)[:1])
        if matches:
            tecnica_id = matches[0].id
            razon = f"categoria~proceso ({fc.categoria_gramatical})"
    plan.append({
        "flashcard_id": fc.id,
        "frente": fc.frente[:40],
        "categoria_actual": fc.categoria_gramatical,
        "tecnica_sugerida_id": tecnica_id,
        "razon": razon,
    })

from collections import Counter
razones = Counter(p["razon"] for p in plan)
print(f"\n  Estrategia de backfill (sobre 50 flashcards):")
for r, n in razones.items():
    print(f"    {r:<40} {n}")

print(f"\n  Sin backfill automatico: {sum(1 for p in plan if p['tecnica_sugerida_id'] is None)} de {len(plan)}")
print(f"  Estas quedan 'null' y hay que clasificarlas a mano en admin.")

if args.csv:
    path = Path(args.csv)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(plan[0].keys()) if plan else [])
        w.writeheader()
        for p in plan:
            w.writerow(p)
    print(f"\n  [OK] Plan exportado a {path} ({len(plan)} filas)")

header("F", "PROXIMO PASO")
print("  Este script es DRY-RUN. NO ha modificado nada.")
print("  Si decides hacer la migracion, el bloque real (no este) es:")
print("    1. Editar core/models_lectura.py: añadir FK 'tecnica' + 'nivel_mcer'")
print("    2. python manage.py makemigrations")
print("    3. python manage.py migrate")
print("    4. python scripts/_backfill_flashcards.py --apply")
print("    5. Editar core/views_flashcards*.py: filter(nivel_mcer=user.nivel)")