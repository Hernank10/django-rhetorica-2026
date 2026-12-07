"""_gen_migration_enrich.py - Genera una data migration para enriquecer payloads A1.

En vez de correr _enrich_payloads.py en Shell (que no tienes), esta migration
se aplica automaticamente al hacer `python manage.py migrate` en el deploy.

Uso:
    python scripts/_gen_migration_enrich.py           # DRY-RUN: muestra que haria
    python scripts/_gen_migration_enrich.py --apply   # genera el archivo .py
"""
import os, sys, argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--apply", action="store_true")
args = parser.parse_args()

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

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

# Detectar la ultima migracion de core
MIG_DIR = ROOT / "core" / "migrations"
if not MIG_DIR.exists():
    print(f"  [FAIL] {MIG_DIR} no existe"); sys.exit(1)

migs = sorted([p for p in MIG_DIR.glob("0*.py") if p.name != "__init__.py"])
if not migs:
    print("  [FAIL] no hay migraciones previas"); sys.exit(1)

ultima = migs[-1].stem
num_ultima = ultima.split("_")[0]
num_nueva = f"{int(num_ultima) + 1:04d}"
nombre = f"{num_nueva}_enrich_a1_payloads_explicacion.py"
destino = MIG_DIR / nombre

header("A", "ESTADO")
print(f"  Ultima migracion: {ultima}")
print(f"  Nueva migracion:  {nombre}")
print(f"  Destino:          {destino}")

if destino.exists():
    print(f"\n  [SKIP] ya existe. Nada que generar.")
    sys.exit(0)

# Contenido de la migration
MIGRATION_CONTENT = '''"""Data migration: enriquece payloads de ejercicios A1 con explicacion.

Generada por _gen_migration_enrich.py.
Aplica la misma logica que scripts/_enrich_payloads.py, pero como data migration
para que corra automaticamente en `manage.py migrate` (deploy de Render).

- Solo modifica ejercicios reales (no placeholders).
- Solo anade payload["explicacion"] desde TecnicaLectura.explicacion.
- Idempotente: si el payload ya tiene explicacion, skip.
- Reversible: reverse_code borra la clave "explicacion".
"""
from django.db import migrations

PLACEHOLDER_PATTERNS = [
    "(repaso)",
    "\\u00bfA qu\\u00e9 t\\u00e9cnica corresponde",  # "¿A qué técnica corresponde"
    "corresponde esta descripci\\u00f3n",           # "corresponde esta descripción"
    "\\u00bfQu\\u00e9 haces para",                   # "¿Qué haces para"
]

def _is_placeholder(enunciado):
    if not enunciado:
        return True
    for p in PLACEHOLDER_PATTERNS:
        if p in enunciado:
            return True
    return False


def enrich_a1_payloads(apps, schema_editor):
    EjercicioLectura = apps.get_model("core", "EjercicioLectura")
    TecnicaLectura = apps.get_model("core", "TecnicaLectura")

    a1_ids = list(
        TecnicaLectura.objects.filter(nivel_mcer="A1").values_list("id", flat=True)
    )

    actualizados = 0
    saltados_placeholder = 0
    saltados_ya_enriquecidos = 0

    for ej in EjercicioLectura.objects.filter(tecnica_id__in=a1_ids).select_related("tecnica"):
        if _is_placeholder(ej.enunciado):
            saltados_placeholder += 1
            continue
        payload = ej.payload if isinstance(ej.payload, dict) else {}
        if payload.get("explicacion"):
            saltados_ya_enriquecidos += 1
            continue
        expl = (getattr(ej.tecnica, "explicacion", "") or "").strip()
        if not expl and ej.tecnica:
            expl = f"Aplica la tecnica: {{ej.tecnica.titulo}}."
        if not expl:
            continue
        payload = dict(payload)
        payload["explicacion"] = expl[:250]
        ej.payload = payload
        ej.save(update_fields=["payload"])
        actualizados += 1

    if actualizados:
        print(
            f"  [migration] enriquecidos {{actualizados}} ejercicios A1 "
            f"(placeholders: {{saltados_placeholder}}, ya-enriquecidos: {{saltados_ya_enriquecidos}})"
        )


def reverse_enrich(apps, schema_editor):
    """Borra la clave 'explicacion' del payload de los ejercicios A1."""
    EjercicioLectura = apps.get_model("core", "EjercicioLectura")
    TecnicaLectura = apps.get_model("core", "TecnicaLectura")

    a1_ids = list(
        TecnicaLectura.objects.filter(nivel_mcer="A1").values_list("id", flat=True)
    )

    revertidos = 0
    for ej in EjercicioLectura.objects.filter(tecnica_id__in=a1_ids):
        payload = ej.payload if isinstance(ej.payload, dict) else {}
        if "explicacion" not in payload:
            continue
        payload = dict(payload)
        del payload["explicacion"]
        ej.payload = payload
        ej.save(update_fields=["payload"])
        revertidos += 1

    if revertidos:
        print(f"  [migration-reverse] borrada explicacion de {{revertidos}} ejercicios A1")


class Migration(migrations.Migration):
    dependencies = [
        ("core", "{ultima}"),
    ]

    operations = [
        migrations.RunPython(enrich_a1_payloads, reverse_enrich),
    ]
'''

# Render template
contenido_final = MIGRATION_CONTENT.replace("{ultima}", ultima).replace("{{", "{").replace("}}", "}")

header("B", "CONTENIDO")
print(contenido_final[:800])
print("  ...")
print(f"  Total: {len(contenido_final)} chars")

header("C", "APLICAR" if args.apply else "DRY-RUN")
if not args.apply:
    print("  DRY-RUN. No se ha creado el archivo.")
    print("  Para crearlo: python scripts/_gen_migration_enrich.py --apply")
    sys.exit(0)

destino.write_text(contenido_final, encoding="utf-8")
print(f"  [OK] Creado: {destino}")

# Verificar que compila
import subprocess
r = subprocess.run([sys.executable, "-m", "py_compile", str(destino)],
                   capture_output=True, text=True)
if r.returncode != 0:
    print(f"  [FAIL] no compila:\n{r.stderr}")
    sys.exit(1)
print(f"  [OK] compila")

header("D", "VERIFICAR CON makemigrations --check")
r = subprocess.run([sys.executable, "manage.py", "makemigrations", "--check", "core"],
                   cwd=str(ROOT), capture_output=True, text=True)
if r.returncode == 0:
    print("  [OK] Django reconoce la migration como valida")
else:
    print(f"  [WARN] makemigrations --check dice: {r.stdout[:200]}")