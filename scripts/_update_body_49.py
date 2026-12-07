import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps
TX = apps.get_model("core", "Texto")

nuevo = """Pablo vive en una casa pequeña cerca del mar. La casa es blanca y tiene dos dormitorios, un baño y una cocina. En el salón hay un sofá azul, una mesa de madera y una televisión. La cocina también es blanca y tiene una ventana grande. Desde la ventana se ve el mar y, por la mañana, Pablo desayuna mirando las olas.

Delante de la casa hay un jardín pequeño. En el jardín hay muchas flores de colores y un árbol viejo. A Pablo le gusta su casa porque es tranquila y siempre hay sol. Los fines de semana invita a sus amigos a comer en el jardín. Preparan una mesa grande, ponen música suave y hablan hasta que se hace de noche.

Pablo tiene un gato gris que se llama Milo. Milo duerme en el sofá azul y por la tarde sale al jardín. Le gusta subir al árbol viejo y mirar el mar desde arriba. A veces, cuando Pablo riega las flores, Milo corre detrás de las mariposas. Pablo se ríe mucho con su gato.

Por la noche, Pablo se sienta en el sofá y lee un libro. Milo se acuesta a su lado. Desde la ventana se ven las luces de los barcos en el mar. Pablo piensa que su casa es el mejor lugar del mundo: es pequeña, es tranquila y siempre hay sol."""

tx = TX.objects.get(id=49)
print(f"ANTES: {len((tx.cuerpo or '').split())} palabras, {len([p for p in tx.cuerpo.split(chr(10)+chr(10)) if p.strip()])} párrafos")
print(f"NUEVO: {len(nuevo.split())} palabras, {len([p for p in nuevo.split(chr(10)+chr(10)) if p.strip()])} párrafos")
if "--apply" in sys.argv:
    tx.cuerpo = nuevo
    tx.save(update_fields=["cuerpo"])
    print("[OK] Texto 49 actualizado")
else:
    print("[DRY-RUN] Para aplicar: --apply")