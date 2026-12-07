# scripts/_archive_generic_courses.py
# Archiva los cursos genéricos (26-39) para que no aparezcan en /cursos/.
# No los borra: cambia estado='archivado'.
# Idempotente. Dry-run por defecto.
# Uso:
#   python scripts\_archive_generic_courses.py           # dry-run
#   python scripts\_archive_generic_courses.py --apply   # aplica

import os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.apps import apps
from django.db import transaction

Curso = apps.get_model("core", "Curso")

# IDs a archivar (genéricos puros)
GENERICOS = list(range(26, 40))  # 26..39 → 14 cursos


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== ARCHIVAR CURSOS GENÉRICOS  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

    stats = {"archivados": 0, "ya_archivados": 0, "no_encontrados": 0, "preservados": 0}

    try:
        with transaction.atomic():
            for cid in GENERICOS:
                curso = Curso.objects.filter(id=cid).first()
                if not curso:
                    print(f"  [WARN] Curso id={cid} no existe")
                    stats["no_encontrados"] += 1
                    continue

                if curso.estado == "archivado":
                    print(f"  [SKIP] id={cid} '{curso.titulo}' ya archivado")
                    stats["ya_archivados"] += 1
                    continue

                print(f"  [ARCH] id={cid} '{curso.titulo}' ({curso.nivel}, {curso.estado}) → archivado")
                curso.estado = "archivado"
                curso.save(update_fields=["estado"])
                stats["archivados"] += 1

            # Cursos preservados (info)
            print("\n  Cursos que SE QUEDAN activos:")
            for c in Curso.objects.exclude(estado="archivado").order_by("id"):
                print(f"    id={c.id:>2} '{c.titulo}'")
                stats["preservados"] += 1

            if not aplicar:
                transaction.set_rollback(True)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        raise

    print("\n" + "=" * 70)
    print("RESUMEN")
    print("=" * 70)
    print(f"  Archivados:     {stats['archivados']}")
    print(f"  Ya archivados:  {stats['ya_archivados']}")
    print(f"  No encontrados: {stats['no_encontrados']}")
    print(f"  Preservados:    {stats['preservados']}")
    if not aplicar:
        print("\n[DRY-RUN] Transacción revertida. Ejecuta con --apply para persistir.")


if __name__ == "__main__":
    run()