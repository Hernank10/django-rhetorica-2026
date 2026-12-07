"""_apply_opcion_m.py - Opcion M1: migracion aditiva Flashcard.tecnica + nivel_mcer.

No backfillea (tecnica=NULL). No borra sistema legacy.
Idempotente: si los campos ya existen, no hace nada.

Uso:
    python scripts/_apply_opcion_m.py --dry-run
    python scripts/_apply_opcion_m.py --apply
"""
import os, sys, re, argparse, subprocess
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--apply", action="store_true")
args = parser.parse_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))

MODELS = ROOT / "core" / "models_lectura.py"
ADMIN  = ROOT / "core" / "admin_lectura.py"

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

header("A", "VERIFICAR MODELO")
if not MODELS.exists():
    print(f"  [FAIL] {MODELS} no existe"); sys.exit(1)

txt = MODELS.read_text(encoding="utf-8")
if "class Flashcard(" not in txt:
    print("  [FAIL] clase Flashcard no encontrada"); sys.exit(1)

if "nivel_mcer = models.CharField" in txt and "tecnica = models.ForeignKey" in txt:
    print("  [SKIP] campos ya existen (idempotente)")
    sys.exit(0)

print("  [OK] clase Flashcard encontrada, campos faltantes")

header("B", "ANCHOR para insertar campos")
# Buscar el ultimo campo de Flashcard antes de creado_en
m = re.search(r"(class Flashcard\(models\.Model\):.*?)(\n    creado_en\s*=\s*models\.DateTimeField)", txt, re.DOTALL)
if not m:
    print("  [FAIL] no se encontro ancla 'creado_en' en Flashcard"); sys.exit(1)
print("  [OK] ancla encontrada (antes de creado_en)")

NUEVOS = '''
    tecnica = models.ForeignKey(
        'TecnicaLectura',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='flashcards',
        help_text='TecnicaLectura asociada (opcional)',
    )
    nivel_mcer = models.CharField(
        max_length=2,
        choices=[('A1','A1'),('A2','A2'),('B1','B1'),
                 ('B2','B2'),('C1','C1'),('C2','C2')],
        blank=True, default='',
        help_text='Nivel MCER (opcional, derivable de tecnica)',
    )
'''

header("C", "EDITAR models_lectura.py" if args.apply else "DRY-RUN models_lectura.py")
if not args.apply:
    print("  [DRY-RUN] Se insertarian estos campos antes de 'creado_en':")
    for l in NUEVOS.strip().split("\n"):
        print(f"    {l}")
else:
    nuevo_txt = m.group(1) + NUEVOS + m.group(2) + txt[m.end(2):]
    MODELS.write_text(nuevo_txt, encoding="utf-8")
    print("  [OK] campos insertados en models_lectura.py")

header("D", "EDITAR admin_lectura.py" if args.apply else "DRY-RUN admin_lectura.py")
if ADMIN.exists():
    atxt = ADMIN.read_text(encoding="utf-8")
    # list_filter
    m_lf = re.search(r"(class FlashcardAdmin\(.*?list_filter\s*=\s*\([^)]+)\)", atxt, re.DOTALL)
    if m_lf and "nivel_mcer" not in m_lf.group(1):
        if args.apply:
            atxt = atxt.replace(m_lf.group(0), m_lf.group(1) + ", 'nivel_mcer', 'tecnica')", 1)
            print("  [OK] 'nivel_mcer', 'tecnica' añadidos a list_filter")
        else:
            print("  [DRY-RUN] Añadiria 'nivel_mcer', 'tecnica' a list_filter")
    else:
        print("  [SKIP] list_filter ya tiene los campos (o regex no matcheo)")

    # autocomplete_fields
    m_ac = re.search(r"(class FlashcardAdmin\(.*?autocomplete_fields\s*=\s*)(\([^)]*\)|\w+)", atxt, re.DOTALL)
    if m_ac and "tecnica" not in m_ac.group(2):
        if args.apply:
            atxt = atxt[:m_ac.start(2)] + "('tecnica',)" + atxt[m_ac.end(2):]
            print("  [OK] 'tecnica' añadido a autocomplete_fields")
        else:
            print("  [DRY-RUN] Añadiria 'tecnica' a autocomplete_fields")

    if args.apply:
        ADMIN.write_text(atxt, encoding="utf-8")
else:
    print(f"  [WARN] {ADMIN} no existe")

header("E", "MIGRACION" if args.apply else "DRY-RUN migracion")
if not args.apply:
    print("  [DRY-RUN] Ejecutaria: makemigrations core && migrate")
    print("\n  [INFO] Para aplicar de verdad:")
    print("    python scripts/_apply_opcion_m.py --apply")
    sys.exit(0)

# Apply real: makemigrations + migrate
print("\n  Ejecutando makemigrations ...")
r = subprocess.run([sys.executable, "manage.py", "makemigrations", "core"],
                   cwd=str(ROOT), capture_output=True, text=True)
print(r.stdout); print(r.stderr)

if r.returncode == 0:
    print("\n  Ejecutando migrate ...")
    r2 = subprocess.run([sys.executable, "manage.py", "migrate"],
                        cwd=str(ROOT), capture_output=True, text=True)
    print(r2.stdout); print(r2.stderr)
    if r2.returncode != 0:
        print("  [FAIL] migrate fallo"); sys.exit(1)

header("F", "POST-VERIFICACION")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django
django.setup()
from django.apps import apps
FC = apps.get_model("core", "Flashcard")

campos = [f.name for f in FC._meta.get_fields() if hasattr(f, "name")]
print(f"  Flashcard.tecnica:    {'OK' if 'tecnica' in campos else 'FAIL'}")
print(f"  Flashcard.nivel_mcer: {'OK' if 'nivel_mcer' in campos else 'FAIL'}")
print(f"  Total flashcards:     {FC.objects.count()}")
print(f"  Con tecnica NULL:     {FC.objects.filter(tecnica__isnull=True).count()}")

print("\n[OK] M1 aplicado.")