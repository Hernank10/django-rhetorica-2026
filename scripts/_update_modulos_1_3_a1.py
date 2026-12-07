# scripts/_update_modulos_1_3_a1.py
# Actualiza los 3 módulos originales (placeholders) del Curso 25 con
# contenido real de Lengua Castellana A1. Idempotente.
# Uso:
#   python scripts\_update_modulos_1_3_a1.py           # dry-run
#   python scripts\_update_modulos_1_3_a1.py --apply   # aplica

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

Curso   = apps.get_model("core", "Curso")
Modulo  = apps.get_model("core", "Modulo")
Leccion = apps.get_model("core", "Leccion")

CURSO_ID = 25

# Contenido real para módulos 1-3
CONTENIDO = {
    1: {
        "titulo": "El alfabeto y la pronunciación",
        "descripcion": "Las 27 letras del castellano, los sonidos vocálicos y las consonantes especiales.",
        "lecciones": [
            {
                "titulo": "El alfabeto español",
                "contenido": (
                    "El alfabeto castellano tiene 27 letras: a, b, c, d, e, f, g, h, i, j, k, l, m, n, "
                    "ñ, o, p, q, r, s, t, u, v, w, x, y, z. La ñ es exclusiva del castellano. Cada letra "
                    "tiene un nombre (a, be, ce, de, e, efe, ge, hache, i, jota, ka, ele, eme, ene, eñe, o, "
                    "pe, cu, erre, ese, te, u, uve, uve doble, equis, ye, zeta) y un sonido propio."
                ),
                "tipo": "teoria", "duracion": 25,
            },
            {
                "titulo": "Las cinco vocales",
                "contenido": (
                    "Las vocales del castellano son cinco: a, e, i, o, u. Cada una tiene un sonido claro "
                    "y constante, independiente de la posición en la palabra. No existen vocales nasales "
                    "ni diptongos que cambien el sonido básico: la 'a' siempre suena /a/."
                ),
                "tipo": "practica", "duracion": 20,
            },
            {
                "titulo": "Consonantes especiales: ñ, ll, rr, ch",
                "contenido": (
                    "La ñ (eñe) es un sonido exclusivo del castellano. Los dígrafos ll (llave, lluvia) y "
                    "rr (perro, carro) representan sonidos únicos. El dígrafo ch (chico, coche) también "
                    "representa un sonido único, aunque la RAE lo excluyó del alfabeto en 2010."
                ),
                "tipo": "teoria", "duracion": 25,
            },
            {
                "titulo": "Práctica: reconocer y clasificar sonidos",
                "contenido": (
                    "Clasifica palabras según su sonido inicial (vocal o consonante). Identifica palabras "
                    "con ñ, ll, rr, ch. Ejemplos: niño (ñ), llave (ll), perro (rr), coche (ch)."
                ),
                "tipo": "mixto", "duracion": 30,
            },
        ],
    },
    2: {
        "titulo": "Reglas ortográficas básicas",
        "descripcion": "Uso de mayúsculas, la h muda, b vs v, y dictado de corrección.",
        "lecciones": [
            {
                "titulo": "Uso de mayúsculas",
                "contenido": (
                    "Se escribe con mayúscula: al inicio de una oración, en nombres propios (personas, "
                    "ciudades, países), después de punto, en siglas (ONU, RAE). No se escribe mayúscula "
                    "en los días de la semana, meses, ni idiomas (lunes, enero, español)."
                ),
                "tipo": "teoria", "duracion": 20,
            },
            {
                "titulo": "La h muda",
                "contenido": (
                    "La h no se pronuncia en castellano, pero se escribe en palabras como hola, hora, "
                    "ahora, huevo, hielo, hielo, hambre. Es importante recordarla porque no se puede "
                    "deducir del sonido: 'ola' (del mar) vs 'hola' (saludo)."
                ),
                "tipo": "teoria", "duracion": 20,
            },
            {
                "titulo": "B y V: cuándo usar cada una",
                "contenido": (
                    "Se escribe con b: palabras que empiezan por bu-, bus-, bur- (bueno, buscar, burro), "
                    "y las terminadas en -bilidad (amabilidad, responsabilidad) excepto movilidad y "
                    "civilidad. Se escribe con v: palabras que empiezan por vice-, viz- (vicepresidente, "
                    "vizconde), y los adjetivos terminados en -avo, -ava (octavo, octava)."
                ),
                "tipo": "practica", "duracion": 30,
            },
            {
                "titulo": "Práctica: dictado y corrección",
                "contenido": (
                    "Ejercicios de dictado con b/v, h muda y mayúsculas. Corrige los errores ortográficos. "
                    "Ejemplo: 'El lunes, mi amigo Humberto vino a la biblioteca.'"
                ),
                "tipo": "mixto", "duracion": 30,
            },
        ],
    },
    3: {
        "titulo": "Acentuación y puntuación",
        "descripcion": "Sílaba tónica, tilde diacrítica y signos de puntuación.",
        "lecciones": [
            {
                "titulo": "La sílaba tónica",
                "contenido": (
                    "En cada palabra polisílaba, una sílaba se pronuncia con más fuerza: es la sílaba "
                    "tónica. Las demás son átonas. Según la posición de la tónica, las palabras son "
                    "agudas (última), llanas (penúltima) o esdrújulas (antepenúltima)."
                ),
                "tipo": "teoria", "duracion": 25,
            },
            {
                "titulo": "Tilde diacrítica",
                "contenido": (
                    "Algunas palabras se distinguen por la tilde: 'el' (artículo) vs 'él' (pronombre), "
                    "'tu' (posesivo) vs 'tú' (pronombre), 'mas' (pero) vs 'más' (cantidad), 'si' "
                    "(condicional) vs 'sí' (afirmación), 'aun' (incluso) vs 'aún' (todavía)."
                ),
                "tipo": "teoria", "duracion": 25,
            },
            {
                "titulo": "Signos de puntuación básicos",
                "contenido": (
                    "El punto (.) cierra una oración. La coma (,) separa elementos de una lista o "
                    "introduce una pausa breve. Los signos de interrogación (¿?) enmarcan preguntas. "
                    "Los signos de exclamación (¡!) enmarcan exclamaciones. En castellano son dobles: "
                    "se abren y se cierran."
                ),
                "tipo": "practica", "duracion": 20,
            },
            {
                "titulo": "Práctica: acentuar y puntuar",
                "contenido": (
                    "Ejercicios de acentuación y puntuación. Corrige oraciones mal puntuadas. "
                    "Ejemplo: '¿Cómo estás? Yo estoy bien, gracias.' → '¿Cómo estás? Yo estoy bien, gracias.'"
                ),
                "tipo": "mixto", "duracion": 30,
            },
        ],
    },
}


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== ACTUALIZAR MÓDULOS 1-3 A1  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

    curso = Curso.objects.filter(id=CURSO_ID).first()
    if not curso:
        print(f"[ERROR] Curso id={CURSO_ID} no existe")
        return

    print(f"Curso: id={curso.id} | {curso.titulo}\n")

    stats = {"mod_ok": 0, "mod_skip": 0, "lec_ok": 0, "lec_skip": 0}

    try:
        with transaction.atomic():
            for orden, data in CONTENIDO.items():
                modulo = Modulo.objects.filter(curso=curso, orden=orden).first()
                if not modulo:
                    print(f"[WARN] Módulo orden={orden} no existe, se salta")
                    continue

                if modulo.titulo == data["titulo"]:
                    print(f"[SKIP] Módulo {orden} ya actualizado: '{modulo.titulo}'")
                    stats["mod_skip"] += 1
                else:
                    print(f"[MOD] Módulo {orden}: '{modulo.titulo}' → '{data['titulo']}'")
                    modulo.titulo = data["titulo"]
                    modulo.descripcion = data["descripcion"]
                    modulo.save()
                    stats["mod_ok"] += 1

                for i, lec_data in enumerate(data["lecciones"], start=1):
                    leccion = Leccion.objects.filter(modulo=modulo, orden=i).first()
                    if not leccion:
                        print(f"  [WARN] Lección orden={i} no existe en módulo {orden}")
                        continue

                    if leccion.titulo == lec_data["titulo"]:
                        print(f"  [SKIP] Lección {i}: '{leccion.titulo}'")
                        stats["lec_skip"] += 1
                        continue

                    print(f"  [LEC] Lección {i}: '{leccion.titulo[:40]}…' → '{lec_data['titulo']}'")
                    leccion.titulo = lec_data["titulo"]
                    leccion.contenido = lec_data["contenido"]
                    leccion.tipo = lec_data["tipo"]
                    leccion.duracion_estimada = lec_data["duracion"]
                    leccion.save()
                    stats["lec_ok"] += 1

            if not aplicar:
                transaction.set_rollback(True)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        raise

    print("\n" + "=" * 70)
    print("RESUMEN")
    print("=" * 70)
    print(f"  Módulos actualizados:    {stats['mod_ok']}")
    print(f"  Módulos ya OK (skip):    {stats['mod_skip']}")
    print(f"  Lecciones actualizadas:  {stats['lec_ok']}")
    print(f"  Lecciones ya OK (skip):  {stats['lec_skip']}")

    if not aplicar:
        print("\n[DRY-RUN] Transacción revertida. Ejecuta con --apply para persistir.")


if __name__ == "__main__":
    run()