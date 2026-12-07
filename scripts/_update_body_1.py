import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
TX = apps.get_model("core", "Texto")

nuevo_cuerpo = """Aquella noche, el viento golpeaba las ventanas del faro con una fuerza desconocida. Marta, la farera, llevaba treinta años encendiendo la luz cada atardecer, pero nunca había visto el mar tan furioso.

A las tres de la madrugada, escuchó un golpe seco contra las rocas. Corrió hacia la ventana: un pequeño bote pesquero luchaba contra las olas.

Sin pensarlo dos veces, Marta bajó las escaleras, encendió la linterna grande y la colocó en el punto más alto del acantilado. Guio al bote hacia la cala durante casi una hora.

Al amanecer, los tres pescadores estaban a salvo. Marta volvió a subir al faro, apagó la linterna y sonrió. Nadie le daría las gracias, pero no lo necesitaba."""

tx = TX.objects.get(id=1)
print("ANTES:")
print(tx.cuerpo)
print()
print(f"Longitud: {len(tx.cuerpo)} chars")
print(f"Párrafos: {len([p for p in tx.cuerpo.split(chr(10)+chr(10)) if p.strip()])}")
print()
print("NUEVO:")
print(nuevo_cuerpo)
print()
print(f"Longitud: {len(nuevo_cuerpo)} chars")
print(f"Párrafos: {len([p for p in nuevo_cuerpo.split(chr(10)+chr(10)) if p.strip()])}")

if "--apply" in sys.argv:
    tx.cuerpo = nuevo_cuerpo
    tx.save(update_fields=["cuerpo"])
    print("\n[OK] Texto 1 actualizado en BD (4 párrafos)")
else:
    print("\n[DRY-RUN] Para aplicar: --apply")