# scripts/_gen_ejercicios_a1.py
# Camino C: crea 36 EjercicioLinguistico A1 reales (3 por cada una de las 12
# lecciones de los módulos 1-3 del Curso 25) y los enlaza vía M2M.
# Limpia los 2 ejercicios de prueba "[TEST-A1]" creados anteriormente.
# Idempotente. Dry-run por defecto.
# Uso:
#   python scripts\_gen_ejercicios_a1.py           # dry-run
#   python scripts\_gen_ejercicios_a1.py --apply   # aplica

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

Leccion              = apps.get_model("core", "Leccion")
EjercicioLinguistico = apps.get_model("core", "EjercicioLinguistico")

CURSO_ID = 25


def mc(enunciado, opciones, correcta, retro, pista):
    """Construye contenido JSON para tipo='multiple_choice'."""
    return {
        "enunciado": enunciado,
        "opciones": opciones,
        "respuesta_correcta": correcta,
        "retroalimentacion_adaptativa": retro,
        "pista": pista,
    }


# 36 ejercicios: (leccion_titulo, titulo, contenido)
EJERCICIOS = [
    # ========= MÓDULO 1: El alfabeto y la pronunciación (12) =========
    # --- El alfabeto español ---
    ("El alfabeto español", "¿Cuántas letras tiene el alfabeto castellano?",
     mc("¿Cuántas letras tiene el alfabeto castellano?",
        ["26", "27", "28"], "27",
        "El alfabeto castellano tiene 27 letras, incluida la ñ.",
        "Cuenta la ñ además de las 26 del latín.")),
    ("El alfabeto español", "¿Qué letra es exclusiva del castellano?",
     mc("¿Qué letra del alfabeto castellano es exclusiva de este idioma?",
        ["ñ", "ll", "rr"], "ñ",
        "La ñ (eñe) es exclusiva del castellano. ll y rr son dígrafos, no letras.",
        "Es la letra con la tilde ondulada encima.")),
    ("El alfabeto español", "¿Cuál de estas palabras empieza por vocal?",
     mc("¿Cuál de estas palabras empieza por vocal?",
        ["ave", "casa", "perro"], "ave",
        "'Ave' empieza por 'a', que es vocal.",
        "Vocal = a, e, i, o, u.")),
    # --- Las cinco vocales ---
    ("Las cinco vocales", "¿Cuántas vocales tiene el castellano?",
     mc("¿Cuántas vocales tiene el castellano?",
        ["5", "6", "7"], "5",
        "Las vocales del castellano son: a, e, i, o, u.",
        "Cuenta con los dedos de una mano.")),
    ("Las cinco vocales", "¿Cuáles son las vocales del castellano?",
     mc("¿Cuáles son las vocales del castellano?",
        ["a, e, i, o, u", "a, b, c, d, e", "a, e, i, u"], "a, e, i, o, u",
        "El castellano tiene cinco vocales: a, e, i, o, u.",
        "Son cinco letras que se pronuncian con la boca abierta.")),
    ("Las cinco vocales", "¿Cuál de estas palabras tiene tres vocales seguidas?",
     mc("¿Cuál de estas palabras tiene tres vocales seguidas?",
        ["poesía", "casa", "sol"], "poesía",
        "'Poesía' contiene 'oeí', tres vocales seguidas.",
        "Es una palabra relacionada con la literatura.")),
    # --- Consonantes especiales ---
    ("Consonantes especiales: ñ, ll, rr, ch", "¿Qué palabra contiene la letra ñ?",
     mc("¿Qué palabra contiene la letra ñ?",
        ["niño", "casa", "coche"], "niño",
        "'Niño' contiene la ñ: n-i-ñ-o.",
        "Es una palabra para referirse a un niño pequeño.")),
    ("Consonantes especiales: ñ, ll, rr, ch", "¿Qué palabra contiene el dígrafo ll?",
     mc("¿Qué palabra contiene el dígrafo ll (dos eles juntas)?",
        ["llave", "pero", "peso"], "llave",
        "'Llave' lleva ll al inicio: ll-a-v-e.",
        "Objeto para abrir puertas.")),
    ("Consonantes especiales: ñ, ll, rr, ch", "¿Qué palabra contiene el dígrafo rr?",
     mc("¿Qué palabra contiene el dígrafo rr (dos erres)?",
        ["perro", "pero", "peso"], "perro",
        "'Perro' lleva rr: p-e-rr-o. 'Pero' (conjunción) solo lleva una r.",
        "Es un animal doméstico.")),
    # --- Práctica: reconocer y clasificar sonidos ---
    ("Práctica: reconocer y clasificar sonidos", "¿Qué palabra tiene más vocales que consonantes?",
     mc("¿Qué palabra tiene más vocales que consonantes?",
        ["murciélago", "sol", "casa"], "murciélago",
        "'Murciélago' tiene 5 vocales (u,i,é,a,o) y 5 consonantes.",
        "Es un animal que vuela de noche.")),
    ("Práctica: reconocer y clasificar sonidos", "¿Qué palabra empieza por consonante?",
     mc("¿Qué palabra empieza por consonante?",
        ["casa", "ave", "isla"], "casa",
        "'Casa' empieza por 'c', que es consonante.",
        "Consonante = cualquier letra que no sea a, e, i, o, u.")),
    ("Práctica: reconocer y clasificar sonidos", "¿Cuántas consonantes tiene la palabra 'sol'?",
     mc("¿Cuántas consonantes tiene la palabra 'sol'?",
        ["1", "2", "3"], "2",
        "'Sol' tiene 1 vocal (o) y 2 consonantes (s, l).",
        "Cuenta solo las consonantes, no la vocal.")),

    # ========= MÓDULO 2: Reglas ortográficas básicas (12) =========
    # --- Uso de mayúsculas ---
    ("Uso de mayúsculas", "¿Cuál se escribe con mayúscula?",
     mc("¿Cuál de estas palabras se escribe con mayúscula?",
        ["Madrid", "lunes", "español"], "Madrid",
        "Los nombres propios de ciudades se escriben con mayúscula. Los días y los idiomas no.",
        "Es una ciudad.")),
    ("Uso de mayúsculas", "¿Cuál NO se escribe con mayúscula?",
     mc("¿Cuál de estas palabras NO se escribe con mayúscula?",
        ["lunes", "Madrid", "Juan"], "lunes",
        "Los días de la semana van en minúscula: lunes, martes, miércoles...",
        "Es el primer día de la semana laboral.")),
    ("Uso de mayúsculas", "Completa: '___ es mi amigo.'",
     mc("Completa: '___ es mi amigo.'",
        ["juan", "Juan", "JUAN"], "Juan",
        "Los nombres de personas se escriben con mayúscula inicial.",
        "Solo la primera letra va en mayúscula.")),
    # --- La h muda ---
    ("La h muda", "¿Qué palabra lleva h?",
     mc("¿Qué palabra lleva h?",
        ["hola", "ora", "ola"], "hola",
        "'Hola' (saludo) lleva h. 'Ola' (del mar) no lleva h.",
        "Es un saludo.")),
    ("La h muda", "¿Cuál está bien escrita?",
     mc("¿Cuál de estas palabras está bien escrita?",
        ["ahora", "aora", "ahura"], "ahora",
        "'Ahora' lleva h intercalada: a-h-o-r-a.",
        "Significa 'en este momento'.")),
    ("La h muda", "En 'ola' y 'hola', ¿cuál es un saludo?",
     mc("En 'ola' y 'hola', ¿cuál es un saludo?",
        ["ola", "hola", "las dos"], "hola",
        "'Hola' es el saludo. 'Ola' es una onda del mar.",
        "La que lleva h.")),
    # --- B y V ---
    ("B y V: cuándo usar cada una", "¿Cuál se escribe con b?",
     mc("¿Cuál de estas palabras se escribe con b?",
        ["bueno", "vicioso", "vano"], "bueno",
        "'Bueno' lleva b (bu-). 'Vicioso' y 'vano' llevan v.",
        "Significa 'de buena calidad'.")),
    ("B y V: cuándo usar cada una", "¿Cuál se escribe con v?",
     mc("¿Cuál de estas palabras se escribe con v?",
        ["vicepresidente", "bicepresidente", "bise presidente"], "vicepresidente",
        "Las palabras que empiezan por vice- se escriben con v.",
        "Es el segundo cargo después del presidente.")),
    ("B y V: cuándo usar cada una", "¿Cuál es correcta?",
     mc("¿Cuál de estas palabras está bien escrita?",
        ["octavo", "octabo", "ogtabo"], "octavo",
        "Los adjetivos terminados en -avo, -ava se escriben con v.",
        "Es el número 8 en una serie.")),
    # --- Práctica: dictado y corrección ---
    ("Práctica: dictado y corrección", "Corrige: 'el lunes mi amigo vino'",
     mc("Corrige: 'el lunes mi amigo vino'",
        ["El lunes mi amigo vino.", "el Lunes mi amigo vino.", "El Lunes Mi Amigo Vino."],
        "El lunes mi amigo vino.",
        "Solo la primera palabra va en mayúscula. 'lunes' va en minúscula.",
        "Regla: mayúscula al inicio de la oración.")),
    ("Práctica: dictado y corrección", "Corrige: 'mi amigo humberto vino'",
     mc("Corrige: 'mi amigo humberto vino'",
        ["Mi amigo Humberto vino.", "mi amigo humberto vino.", "Mi Amigo Humberto Vino."],
        "Mi amigo Humberto vino.",
        "Inicio de oración y nombre propio con mayúscula inicial; el resto en minúscula.",
        "Humberto es un nombre propio.")),
    ("Práctica: dictado y corrección", "¿Cuál es correcta?",
     mc("¿Cuál de estas oraciones está bien escrita?",
        ["Vine a la biblioteca.", "vine a la biblioteca.", "Vine A La Biblioteca."],
        "Vine a la biblioteca.",
        "Solo la primera letra va en mayúscula. El resto en minúscula.",
        "Mayúscula solo al principio.")),

    # ========= MÓDULO 3: Acentuación y puntuación (12) =========
    # --- La sílaba tónica ---
    ("La sílaba tónica", "¿Cuál es la sílaba tónica en 'casa'?",
     mc("¿Cuál es la sílaba tónica en la palabra 'casa'?",
        ["ca", "sa", "las dos"], "ca",
        "'Casa' es llana: la sílaba tónica es 'ca' (penúltima).",
        "Se pronuncia con más fuerza.")),
    ("La sílaba tónica", "¿Cuál es aguda?",
     mc("¿Cuál de estas palabras es aguda (tónica en la última sílaba)?",
        ["canción", "casa", "médico"], "canción",
        "En 'canción', la sílaba tónica es 'ción' (la última).",
        "Las agudas llevan tilde si acaban en vocal, -n o -s.")),
    ("La sílaba tónica", "¿Cuál es esdrújula?",
     mc("¿Cuál de estas palabras es esdrújula (tónica en la antepenúltima)?",
        ["médico", "canción", "casa"], "médico",
        "En 'médico', la sílaba tónica es 'mé' (antepenúltima).",
        "Las esdrújulas siempre llevan tilde.")),
    # --- Tilde diacrítica ---
    ("Tilde diacrítica", "En 'él' y 'el', ¿cuál es pronombre?",
     mc("En 'él' y 'el', ¿cuál es pronombre personal?",
        ["él", "el", "las dos"], "él",
        "'Él' (con tilde) es pronombre. 'El' (sin tilde) es artículo.",
        "El que lleva tilde.")),
    ("Tilde diacrítica", "En 'tú' y 'tu', ¿cuál es posesivo?",
     mc("En 'tú' y 'tu', ¿cuál es posesivo?",
        ["tú", "tu", "las dos"], "tu",
        "'Tu' (sin tilde) es posesivo ('tu casa'). 'Tú' (con tilde) es pronombre.",
        "El que va antes de un sustantivo.")),
    ("Tilde diacrítica", "En 'sí' y 'si', ¿cuál es afirmación?",
     mc("En 'sí' y 'si', ¿cuál es una afirmación?",
        ["sí", "si", "las dos"], "sí",
        "'Sí' (con tilde) afirma. 'Si' (sin tilde) es condicional ('si llueve...').",
        "El que responde 'sí' a una pregunta.")),
    # --- Signos de puntuación básicos ---
    ("Signos de puntuación básicos", "¿Qué signo cierra una pregunta?",
     mc("¿Qué signo cierra una pregunta en castellano?",
        ["?", "¿", "."], "?",
        "En castellano las preguntas se abren con ¿ y se cierran con ?.",
        "El de cierre.")),
    ("Signos de puntuación básicos", "¿Cómo se abre una interrogación en castellano?",
     mc("¿Cómo se abre una interrogación en castellano?",
        ["?", "¿", "¡"], "¿",
        "El castellano usa signos dobles: ¿ para abrir, ? para cerrar.",
        "Es el signo invertido.")),
    ("Signos de puntuación básicos", "¿Cuál es correcta?",
     mc("¿Cuál de estas oraciones está bien puntuada?",
        ["¿Cómo estás?", "?Cómo estás?", "Como estás"], "¿Cómo estás?",
        "Las interrogaciones necesitan apertura (¿) y cierre (?).",
        "Signos dobles: apertura y cierre.")),
    # --- Práctica: acentuar y puntuar ---
    ("Práctica: acentuar y puntuar", "Corrige: 'como estas'",
     mc("Corrige: 'como estas'",
        ["¿Cómo estás?", "¿Como estas?", "como estas"], "¿Cómo estás?",
        "Es una pregunta: lleva signos de interrogación y tildes en 'cómo' y 'estás'.",
        "Pregunta + tildes.")),
    ("Práctica: acentuar y puntuar", "Puntúa: 'yo estoy bien gracias'",
     mc("Puntúa: 'yo estoy bien gracias'",
        ["Yo estoy bien, gracias.", "yo estoy bien gracias", "Yo estoy bien gracias"],
        "Yo estoy bien, gracias.",
        "Coma antes de 'gracias' y punto final.",
        "Falta coma y punto.")),
    ("Práctica: acentuar y puntuar", "Acentúa: 'el arbol es alto'",
     mc("Acentúa: 'el arbol es alto'",
        ["El árbol es alto.", "el arbol es alto", "El arbol es alto"],
        "El árbol es alto.",
        "'Árbol' es llana acabada en -l, lleva tilde en la á. Inicio con mayúscula y punto final.",
        "Tilde en 'árbol'.")),
]


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== GEN 36 EJERCICIOS A1  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

    stats = {"tests_del": 0, "ej_ok": 0, "ej_skip": 0, "m2m_add": 0}

    try:
        with transaction.atomic():
            # 1) Limpiar los 2 ejercicios de prueba "[TEST-A1]"
            test_qs = EjercicioLinguistico.objects.filter(titulo__startswith="[TEST-A1]")
            print(f"Eliminando {test_qs.count()} ejercicios de prueba:")
            for ej in test_qs:
                # Desenlazar de cualquier lección
                for lec in ej.lecciones_relacionadas.all():
                    lec.ejercicios_relacionados.remove(ej)
                print(f"  [DEL] id={ej.id} '{ej.titulo}'")
                ej.delete()
                stats["tests_del"] += 1

            # 2) Crear los 36 ejercicios
            print(f"\nCreando {len(EJERCICIOS)} ejercicios A1 reales:")
            for lec_titulo, titulo, contenido in EJERCICIOS:
                lec = Leccion.objects.filter(
                    modulo__curso_id=CURSO_ID, titulo=lec_titulo
                ).first()
                if not lec:
                    print(f"  [WARN] Lección '{lec_titulo}' no encontrada, se salta '{titulo}'")
                    continue

                ej, created = EjercicioLinguistico.objects.get_or_create(
                    titulo=titulo,
                    defaults={
                        "categoria": "lengua_a1",
                        "nivel": 1,
                        "tipo": "multiple_choice",
                        "puntos": 10,
                        "contenido": contenido,
                    },
                )
                stats["ej_ok" if created else "ej_skip"] += 1
                status = "OK" if created else "SKIP"
                print(f"  [{status}] id={ej.id:>5} → '{lec_titulo[:30]:<30}' :: {titulo[:45]}")

                # Enlazar M2M (idempotente)
                if not lec.ejercicios_relacionados.filter(id=ej.id).exists():
                    lec.ejercicios_relacionados.add(ej)
                    stats["m2m_add"] += 1

            if not aplicar:
                transaction.set_rollback(True)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        raise

    print("\n" + "=" * 70)
    print("RESUMEN")
    print("=" * 70)
    print(f"  Ejercicios de prueba eliminados: {stats['tests_del']}")
    print(f"  Ejercicios A1 creados:           {stats['ej_ok']}")
    print(f"  Ejercicios ya existentes (skip): {stats['ej_skip']}")
    print(f"  Vínculos M2M añadidos:           {stats['m2m_add']}")
    if not aplicar:
        print("\n[DRY-RUN] Transacción revertida. Ejecuta con --apply para persistir.")


if __name__ == "__main__":
    run()