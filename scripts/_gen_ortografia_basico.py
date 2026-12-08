# scripts/_gen_ortografia_basico.py
# Reescribe Course 15 "Ortografía" con contenido real A1:
# - Limpia M2M basura de las 12 lecciones
# - Renombra 4 módulos con títulos reales
# - Reescribe 12 lecciones con contenido HTML, tipo válido, duración y puntos
# - Crea 36 EjercicioLinguistico A1 (3 por lección) y los enlaza vía M2M
# - Elimina 4 evaluaciones con tipo='modulo' (inválido)
# - Crea 1 evaluación final con 10 preguntas A1
# - Recalcula duracion_estimada y puntos_totales
# Idempotente. Dry-run por defecto.
# Uso:
#   python scripts\_gen_ortografia_basico.py           # dry-run
#   python scripts\_gen_ortografia_basico.py --apply   # aplica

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
from django.db.models import Sum

Curso              = apps.get_model("core", "Curso")
Modulo             = apps.get_model("core", "Modulo")
Leccion            = apps.get_model("core", "Leccion")
EjercicioLinguistico = apps.get_model("core", "EjercicioLinguistico")
EvaluacionCurso    = apps.get_model("core", "EvaluacionCurso")
PreguntaEvaluacion = apps.get_model("core", "PreguntaEvaluacion")

CURSO_ID = 15


def mc(enunciado, opciones, correcta, retro, pista):
    return {
        "enunciado": enunciado,
        "opciones": opciones,
        "respuesta_correcta": correcta,
        "retroalimentacion_adaptativa": retro,
        "pista": pista,
    }


# ==========================================================================
# CONTENIDO
# ==========================================================================

MODULOS = [
    # -------- MÓDULO 1: Las letras del español --------
    {
        "orden": 1,
        "titulo": "Las letras del español",
        "descripcion": "Reglas de uso de b/v, h muda, g/j, ll/y y c/z.",
        "lecciones": [
            {
                "orden": 1, "titulo": "B y V: cuándo usar cada una", "tipo": "teoria",
                "contenido": (
                    "<h2>B y V</h2>"
                    "<p>Se escribe con <b>b</b>: palabras que empiezan por bu-, bus-, bur- "
                    "(bueno, buscar, burro), y las terminadas en -bilidad (amabilidad, "
                    "responsabilidad) excepto movilidad y civilidad.</p>"
                    "<p>Se escribe con <b>v</b>: palabras que empiezan por vice-, viz- "
                    "(vicepresidente, vizconde), y los adjetivos terminados en -avo, -ava "
                    "(octavo, octava).</p>"
                ),
                "ejercicios": [
                    ("B y V: ¿Cuál se escribe con b?",
                     mc("¿Cuál de estas palabras se escribe con b?",
                        ["bueno", "vicioso", "vano"], "bueno",
                        "'Bueno' empieza por bu-, se escribe con b.",
                        "Empieza por bu-.")),
                    ("B y V: ¿Cuál se escribe con v?",
                     mc("¿Cuál de estas palabras se escribe con v?",
                        ["octavo", "octabo", "ogtabo"], "octavo",
                        "Los adjetivos terminados en -avo, -ava se escriben con v.",
                        "Es el número 8 en una serie.")),
                    ("B y V: prefijo vice-",
                     mc("¿Cuál de estas palabras se escribe con v?",
                        ["vicepresidente", "bicepresidente", "bise presidente"], "vicepresidente",
                        "Las palabras que empiezan por vice- se escriben con v.",
                        "Segundo cargo después del presidente.")),
                ],
            },
            {
                "orden": 2, "titulo": "La h muda", "tipo": "teoria",
                "contenido": (
                    "<h2>La h muda</h2>"
                    "<p>La h no se pronuncia en castellano, pero se escribe en muchas palabras: "
                    "hola, hora, ahora, huevo, hielo, hambre, hielo.</p>"
                    "<p>Es importante recordarla porque no se puede deducir del sonido: "
                    "<b>ola</b> (del mar) vs <b>hola</b> (saludo).</p>"
                ),
                "ejercicios": [
                    ("H muda: ¿Cuál lleva h?",
                     mc("¿Cuál de estas palabras lleva h?",
                        ["hola", "ora", "ola"], "hola",
                        "'Hola' (saludo) lleva h. 'Ola' (del mar) no lleva h.",
                        "Es un saludo.")),
                    ("H muda: palabra bien escrita",
                     mc("¿Cuál de estas palabras está bien escrita?",
                        ["ahora", "aora", "ahura"], "ahora",
                        "'Ahora' lleva h intercalada: a-h-o-r-a.",
                        "Significa 'en este momento'.")),
                    ("H muda: ola vs hola",
                     mc("En 'ola' y 'hola', ¿cuál es un saludo?",
                        ["ola", "hola", "las dos"], "hola",
                        "'Hola' es el saludo. 'Ola' es una onda del mar.",
                        "La que lleva h.")),
                ],
            },
            {
                "orden": 3, "titulo": "G/J, LL/Y, C/Z", "tipo": "practica",
                "contenido": (
                    "<h2>G/J, LL/Y, C/Z</h2>"
                    "<p><b>G/J</b>: se escribe con g antes de a, o, u (gato, gota, gusto); "
                    "con j antes de e, i (jefe, jirafa) — salvo excepciones como 'geranio'.</p>"
                    "<p><b>LL/Y</b>: ll en palabras como llave, lluvia; y en palabras como "
                    "yate, payaso. La pronunciación varía por región.</p>"
                    "<p><b>C/Z</b>: c antes de e, i (cine, cena); z antes de a, o, u "
                    "(zapato, zona, zumo). En América se pronuncian igual.</p>"
                ),
                "ejercicios": [
                    ("G/J: ¿Cuál se escribe con g?",
                     mc("¿Cuál de estas palabras se escribe con g?",
                        ["gato", "jato", "jato y gato"], "gato",
                        "Las palabras con sonido /g/ antes de a, o, u se escriben con g.",
                        "Es un animal doméstico que maúlla.")),
                    ("G/J: ¿Cuál se escribe con j?",
                     mc("¿Cuál de estas palabras se escribe con j?",
                        ["jirafa", "girafa", "llirafa"], "jirafa",
                        "Ante e, i el sonido gutural se escribe con j.",
                        "Animal africano de cuello largo.")),
                    ("LL/Y: ¿Cuál se escribe con ll?",
                     mc("¿Cuál de estas palabras se escribe con ll?",
                        ["llave", "yave", "hllave"], "llave",
                        "'Llave' lleva ll al inicio: ll-a-v-e.",
                        "Objeto para abrir puertas.")),
                ],
            },
        ],
    },
    # -------- MÓDULO 2: La acentuación --------
    {
        "orden": 2,
        "titulo": "La acentuación",
        "descripcion": "Sílaba tónica, hiatos, diptongos y tilde diacrítica.",
        "lecciones": [
            {
                "orden": 1, "titulo": "La sílaba tónica", "tipo": "teoria",
                "contenido": (
                    "<h2>La sílaba tónica</h2>"
                    "<p>En cada palabra polisílaba, una sílaba se pronuncia con más fuerza: "
                    "es la <b>sílaba tónica</b>. Las demás son átonas.</p>"
                    "<p>Según la posición de la tónica:</p>"
                    "<ul><li><b>Agudas</b>: última sílaba (canción).</li>"
                    "<li><b>Llanas</b>: penúltima sílaba (casa).</li>"
                    "<li><b>Esdrújulas</b>: antepenúltima (médico).</li></ul>"
                ),
                "ejercicios": [
                    ("Sílaba tónica: 'casa'",
                     mc("¿Cuál es la sílaba tónica en la palabra 'casa'?",
                        ["ca", "sa", "las dos"], "ca",
                        "'Casa' es llana: la tónica es 'ca' (penúltima).",
                        "Se pronuncia con más fuerza.")),
                    ("Sílaba tónica: aguda",
                     mc("¿Cuál de estas palabras es aguda?",
                        ["canción", "casa", "médico"], "canción",
                        "En 'canción', la tónica es 'ción' (última).",
                        "Lleva tilde si acaba en vocal, -n o -s.")),
                    ("Sílaba tónica: esdrújula",
                     mc("¿Cuál de estas palabras es esdrújula?",
                        ["médico", "canción", "casa"], "médico",
                        "En 'médico', la tónica es 'mé' (antepenúltima).",
                        "Las esdrújulas siempre llevan tilde.")),
                ],
            },
            {
                "orden": 2, "titulo": "Hiatos y diptongos", "tipo": "teoria",
                "contenido": (
                    "<h2>Hiatos y diptongos</h2>"
                    "<p><b>Diptongo</b>: dos vocales en la misma sílaba (aire: ai-re). "
                    "Vocales abiertas (a,e,o) + cerradas (i,u) o viceversa, o dos cerradas.</p>"
                    "<p><b>Hiato</b>: dos vocales en sílabas distintas (po-e-ta). "
                    "Dos vocales abiertas juntas (a,e,o) siempre forman hiato.</p>"
                    "<p>Los hiatos con vocal cerrada tónica (í, ú) siempre llevan tilde: "
                    "país, raíz, baúl.</p>"
                ),
                "ejercicios": [
                    ("Diptongo: 'aire'",
                     mc("En 'aire', ¿hay diptongo o hiato?",
                        ["diptongo", "hiato", "ninguno"], "diptongo",
                        "'Aire' se divide ai-re: diptongo.",
                        "Dos vocales en la misma sílaba.")),
                    ("Hiato: 'poesía'",
                     mc("¿Cuántas sílabas tiene 'poesía'?",
                        ["2", "3", "4"], "4",
                        "Po-e-sí-a: hiato (po-e y í-a) + tónica en 'sí'.",
                        "Cada vocal en sílaba distinta.")),
                    ("Tilde en hiatos",
                     mc("¿Cuál está bien escrita?",
                        ["país", "pais", "paìs"], "país",
                        "Los hiatos con í, ú tónica siempre llevan tilde: país.",
                        "Vocal cerrada tónica.")),
                ],
            },
            {
                "orden": 3, "titulo": "Tilde diacrítica", "tipo": "practica",
                "contenido": (
                    "<h2>Tilde diacrítica</h2>"
                    "<p>Algunas palabras se distinguen por la tilde:</p>"
                    "<ul>"
                    "<li><b>el</b> (artículo) vs <b>él</b> (pronombre).</li>"
                    "<li><b>tu</b> (posesivo) vs <b>tú</b> (pronombre).</li>"
                    "<li><b>mas</b> (pero) vs <b>más</b> (cantidad).</li>"
                    "<li><b>si</b> (condicional) vs <b>sí</b> (afirmación).</li>"
                    "<li><b>aun</b> (incluso) vs <b>aún</b> (todavía).</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Diacrítica: él vs el",
                     mc("¿Cuál de estas palabras es un pronombre?",
                        ["él", "el", "las dos"], "él",
                        "'Él' (con tilde) es pronombre. 'El' (sin tilde) es artículo.",
                        "El que lleva tilde.")),
                    ("Diacrítica: tú vs tu",
                     mc("¿Cuál de estas palabras es un posesivo?",
                        ["tú", "tu", "las dos"], "tu",
                        "'Tu' (sin tilde) es posesivo ('tu casa').",
                        "El que va antes de un sustantivo.")),
                    ("Diacrítica: sí vs si",
                     mc("¿Cuál de estas palabras es una afirmación?",
                        ["sí", "si", "las dos"], "sí",
                        "'Sí' (con tilde) afirma. 'Si' (sin tilde) es condicional.",
                        "El que responde a una pregunta.")),
                ],
            },
        ],
    },
    # -------- MÓDULO 3: Signos de puntuación I --------
    {
        "orden": 3,
        "titulo": "Signos de puntuación I",
        "descripcion": "El punto, la coma, el punto y coma y los dos puntos.",
        "lecciones": [
            {
                "orden": 1, "titulo": "El punto", "tipo": "teoria",
                "contenido": (
                    "<h2>El punto</h2>"
                    "<p>El <b>punto</b> (.) cierra una oración o un párrafo.</p>"
                    "<ul>"
                    "<li><b>Punto y seguido</b>: separa oraciones dentro del mismo párrafo.</li>"
                    "<li><b>Punto y aparte</b>: separa párrafos.</li>"
                    "<li><b>Punto final</b>: cierra el texto.</li>"
                    "<li>También se usa en abreviaturas: Sr., Dr., etc.</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Punto: fin de oración",
                     mc("¿Qué signo cierra una oración?",
                        [".", "¿", "¡"], ".",
                        "El punto cierra oraciones y párrafos.",
                        "Es un punto.")),
                    ("Punto: abreviatura",
                     mc("¿Cuál de estas abreviaturas lleva punto?",
                        ["Sr.", "Sr", "SR"], "Sr.",
                        "Las abreviaturas llevan punto al final: Sr., Dr., etc.",
                        "Abreviatura de 'señor'.")),
                    ("Punto y aparte",
                     mc("¿Qué separa el punto y aparte?",
                        ["oraciones del mismo párrafo", "párrafos", "capítulos"],
                        "párrafos",
                        "El punto y aparte separa párrafos.",
                        "Va más allá que el punto y seguido.")),
                ],
            },
            {
                "orden": 2, "titulo": "La coma", "tipo": "practica",
                "contenido": (
                    "<h2>La coma</h2>"
                    "<p>La <b>coma</b> (,) separa elementos de una lista o introduce una pausa breve.</p>"
                    "<ul>"
                    "<li>En listas: 'Compré pan, leche y huevos'.</li>"
                    "<li>Antes de pero, sino, aunque: 'Quería ir, pero llovía'.</li>"
                    "<li>En vocativos: 'Juan, ven aquí'.</li>"
                    "<li>En aclaraciones: 'Mi hermano, que vive en Madrid, viene mañana'.</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Coma en listas",
                     mc("¿Cuál está bien puntuada?",
                        ["Compré pan, leche y huevos.", "Compré pan leche y huevos.",
                         "Compré, pan leche y huevos."], "Compré pan, leche y huevos.",
                        "Los elementos de la lista se separan con coma.",
                        "Coma entre los elementos.")),
                    ("Coma antes de 'pero'",
                     mc("¿Cuál está bien puntuada?",
                        ["Quería ir, pero llovía.", "Quería ir pero llovía.",
                         "Quería, ir pero llovía."], "Quería ir, pero llovía.",
                        "Antes de 'pero' va coma.",
                        "Antes de la conjunción adversativa.")),
                    ("Coma en vocativo",
                     mc("¿Cuál está bien puntuada?",
                        ["Juan, ven aquí.", "Juan ven aquí.", "Juan ven, aquí."],
                        "Juan, ven aquí.",
                        "El vocativo va seguido de coma.",
                        "Nombre al inicio + coma.")),
                ],
            },
            {
                "orden": 3, "titulo": "Punto y coma y dos puntos", "tipo": "teoria",
                "contenido": (
                    "<h2>Punto y coma y dos puntos</h2>"
                    "<p><b>Punto y coma</b> (;): pausa mayor que la coma, menor que el punto. "
                    "Se usa en enumeraciones complejas que ya contienen comas, o para "
                    "separar oraciones relacionadas.</p>"
                    "<p><b>Dos puntos</b> (:): anuncian una enumeración, una cita textual, "
                    "o una consecuencia. Ejemplos:</p>"
                    "<ul><li>'Necesito tres cosas: pan, leche y huevos'.</li>"
                    "<li>'Dijo: «Voy a llegar tarde»'.</li></ul>"
                ),
                "ejercicios": [
                    ("Dos puntos: enumeración",
                     mc("¿Cuál está bien puntuada?",
                        ["Necesito tres cosas: pan, leche y huevos.",
                         "Necesito tres cosas, pan, leche y huevos.",
                         "Necesito tres cosas pan, leche y huevos."],
                        "Necesito tres cosas: pan, leche y huevos.",
                        "Los dos puntos anuncian la enumeración.",
                        "Dos puntos antes de la lista.")),
                    ("Dos puntos: cita",
                     mc("¿Cuál está bien puntuada?",
                        ["Dijo: «Voy a llegar tarde».", "Dijo «Voy a llegar tarde».",
                         "Dijo, «Voy a llegar tarde»."], "Dijo: «Voy a llegar tarde».",
                        "Antes de una cita textual van dos puntos.",
                        "Dos puntos antes de comillas.")),
                    ("Punto y coma",
                     mc("¿Cuál usa correctamente el punto y coma?",
                        ["Luis estudia medicina; Ana, derecho.",
                         "Luis estudia medicina, Ana, derecho.",
                         "Luis estudia medicina Ana derecho."],
                        "Luis estudia medicina; Ana, derecho.",
                        "El punto y coma separa oraciones con comas internas.",
                        "Pausa mayor que la coma.")),
                ],
            },
        ],
    },
    # -------- MÓDULO 4: Puntuación II y mayúsculas --------
    {
        "orden": 4,
        "titulo": "Puntuación II y mayúsculas",
        "descripcion": "Comillas, paréntesis, signos de interrogación/exclamación y mayúsculas.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Comillas y paréntesis", "tipo": "teoria",
                "contenido": (
                    "<h2>Comillas y paréntesis</h2>"
                    "<p><b>Comillas</b> (&laquo;&raquo; o \"\"): se usan para citas textuales, "
                    "títulos de obras, o palabras con sentido especial.</p>"
                    "<p><b>Paréntesis</b> ( ): se usan para aclaraciones, datos, fechas, "
                    "o información complementaria. Ej: 'Cervantes (1547-1616) escribió el Quijote'.</p>"
                ),
                "ejercicios": [
                    ("Comillas: cita",
                     mc("¿Cuál está bien puntuada?",
                        ["Dijo: «Hola».", "Dijo: Hola.", "Dijo: (Hola)."],
                        "Dijo: «Hola».",
                        "Las citas textuales van entre comillas.",
                        "Dos puntos + comillas.")),
                    ("Comillas: título",
                     mc("¿Cuál está bien puntuada?",
                        ["Leí «La casa verde».", "Leí La casa verde.",
                         "Leí (La casa verde)."], "Leí «La casa verde».",
                        "Los títulos de libros pueden ir entre comillas.",
                        "Comillas alrededor del título.")),
                    ("Paréntesis: aclaración",
                     mc("¿Cuál está bien puntuada?",
                        ["Cervantes (1547-1616) escribió el Quijote.",
                         "Cervantes, 1547-1616, escribió el Quijote.",
                         "Cervantes 1547-1616 escribió el Quijote."],
                        "Cervantes (1547-1616) escribió el Quijote.",
                        "Los datos aclaratorios van entre paréntesis.",
                        "Paréntesis para fechas.")),
                ],
            },
            {
                "orden": 2, "titulo": "Signos de interrogación y exclamación", "tipo": "practica",
                "contenido": (
                    "<h2>Signos de interrogación y exclamación</h2>"
                    "<p>En castellano son <b>dobles</b>: se abren y se cierran.</p>"
                    "<ul>"
                    "<li>Interrogación: <b>¿…?</b> ¿Cómo estás?</li>"
                    "<li>Exclamación: <b>¡…!</b> ¡Hola!</li>"
                    "</ul>"
                    "<p>Pueden combinarse: ¿¡…!? (raro) o ¡¿…?! (raro).</p>"
                ),
                "ejercicios": [
                    ("Interrogación doble",
                     mc("¿Cuál está bien puntuada?",
                        ["¿Cómo estás?", "?Cómo estás?", "Cómo estás?"],
                        "¿Cómo estás?",
                        "Las interrogaciones necesitan apertura (¿) y cierre (?).",
                        "Signos dobles.")),
                    ("Exclamación doble",
                     mc("¿Cuál está bien puntuada?",
                        ["¡Hola!", "!Hola!", "Hola!"], "¡Hola!",
                        "Las exclamaciones necesitan apertura (¡) y cierre (!).",
                        "Signos dobles.")),
                    ("Combinación ¿? vs ¡!",
                     mc("¿Qué signos lleva una pregunta en castellano?",
                        ["¿ y ?", "¡ y !", "solo ?"], "¿ y ?",
                        "Las preguntas se enmarcan con ¿ y ?.",
                        "Los signos de interrogación.")),
                ],
            },
            {
                "orden": 3, "titulo": "Uso de mayúsculas", "tipo": "practica",
                "contenido": (
                    "<h2>Uso de mayúsculas</h2>"
                    "<p>Se escribe con <b>mayúscula</b>:</p>"
                    "<ul>"
                    "<li>Al inicio de una oración.</li>"
                    "<li>En nombres propios (personas, ciudades, países).</li>"
                    "<li>Después de punto.</li>"
                    "<li>En siglas (ONU, RAE).</li>"
                    "</ul>"
                    "<p>NO se escribe mayúscula en: días de la semana, meses, idiomas "
                    "(lunes, enero, español).</p>"
                ),
                "ejercicios": [
                    ("Mayúscula: nombre propio",
                     mc("¿Cuál se escribe con mayúscula?",
                        ["Madrid", "lunes", "español"], "Madrid",
                        "Los nombres propios de ciudades se escriben con mayúscula.",
                        "Es una ciudad.")),
                    ("Mayúscula: día de la semana",
                     mc("¿Cuál NO se escribe con mayúscula?",
                        ["lunes", "Madrid", "Juan"], "lunes",
                        "Los días de la semana van en minúscula.",
                        "Primer día laboral.")),
                    ("Mayúscula: inicio de oración",
                     mc("Completa: '___ es mi amigo.'",
                        ["juan", "Juan", "JUAN"], "Juan",
                        "Los nombres de personas se escriben con mayúscula inicial.",
                        "Solo la primera letra en mayúscula.")),
                ],
            },
        ],
    },
]


# Evaluación final (10 preguntas A1)
PREGUNTAS_FINALES = [
    ("¿Cuál de estas palabras se escribe con b?",
     ["bueno", "vicioso", "vano"], "bueno"),
    ("¿Cuál de estas palabras se escribe con v?",
     ["octavo", "octabo", "ogtabo"], "octavo"),
    ("¿Cuál de estas palabras lleva h?",
     ["hola", "ora", "ola"], "hola"),
    ("¿Cuál es la sílaba tónica en 'casa'?",
     ["ca", "sa", "las dos"], "ca"),
    ("¿Cuál de estas palabras es aguda?",
     ["canción", "casa", "médico"], "canción"),
    ("¿Cuál de estas palabras es un pronombre?",
     ["él", "el", "las dos"], "él"),
    ("¿Qué signo cierra una oración?",
     [".", "¿", "¡"], "."),
    ("¿Cuál está bien puntuada?",
     ["Compré pan, leche y huevos.", "Compré pan leche y huevos.",
      "Compré, pan leche y huevos."], "Compré pan, leche y huevos."),
    ("¿Cuál está bien puntuada?",
     ["¿Cómo estás?", "?Cómo estás?", "Como estás?"], "¿Cómo estás?"),
    ("¿Cuál se escribe con mayúscula?",
     ["Madrid", "lunes", "español"], "Madrid"),
]


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== REWRITE ORTOGRAFÍA  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

    curso = Curso.objects.filter(id=CURSO_ID).first()
    if not curso:
        print(f"[ERROR] Curso id={CURSO_ID} no existe")
        return
    print(f"Curso: id={curso.id} '{curso.titulo}'\n")

    stats = {
        "m2m_cleared": 0, "lec_cleaned": 0,
        "mod_ok": 0, "lec_ok": 0,
        "ej_ok": 0, "m2m_add": 0,
        "eval_deleted": 0, "eval_ok": 0, "preg_ok": 0,
    }

    try:
        with transaction.atomic():
            # 1) Limpiar M2M de todas las lecciones del curso
            print("1) Limpiando M2M basura...")
            for l in Leccion.objects.filter(modulo__curso=curso):
                n_ej = l.ejercicios_relacionados.count()
                n_tec = l.tecnicas_relacionadas.count()
                if n_ej or n_tec:
                    l.ejercicios_relacionados.clear()
                    l.tecnicas_relacionadas.clear()
                    stats["m2m_cleared"] += n_ej + n_tec
                    stats["lec_cleaned"] += 1
                    print(f"   [CLEAR] id={l.id} '{l.titulo[:40]}' (ej={n_ej}, tec={n_tec})")

            # 2) Renombrar módulos y reescribir lecciones
            print("\n2) Renombrando módulos y reescribiendo lecciones...")
            for mod_data in MODULOS:
                modulo = Modulo.objects.filter(curso=curso, orden=mod_data["orden"]).first()
                if not modulo:
                    print(f"   [WARN] Módulo orden={mod_data['orden']} no encontrado")
                    continue
                print(f"   [MOD] '{modulo.titulo}' → '{mod_data['titulo']}'")
                modulo.titulo = mod_data["titulo"]
                modulo.descripcion = mod_data["descripcion"]
                modulo.save()
                stats["mod_ok"] += 1

                for lec_data in mod_data["lecciones"]:
                    lec = Leccion.objects.filter(modulo=modulo, orden=lec_data["orden"]).first()
                    if not lec:
                        print(f"      [WARN] Lección orden={lec_data['orden']} no encontrada")
                        continue
                    print(f"      [LEC] '{lec.titulo[:40]}' → '{lec_data['titulo']}'")
                    lec.titulo = lec_data["titulo"]
                    lec.contenido = lec_data["contenido"]
                    lec.tipo = lec_data["tipo"]
                    lec.duracion_estimada = 20  # min por lección
                    lec.puntos = 100
                    lec.save()
                    stats["lec_ok"] += 1

                    # 3) Crear + enlazar 3 ejercicios
                    for ej_titulo, ej_cont in lec_data["ejercicios"]:
                        ej, created = EjercicioLinguistico.objects.get_or_create(
                            titulo=ej_titulo,
                            categoria="lengua_a1",
                            defaults={
                                "categoria": "lengua_a1",
                                "nivel": 1,
                                "tipo": "multiple_choice",
                                "puntos": 10,
                                "contenido": ej_cont,
                            },
                        )
                        stats["ej_ok" if created else "ej_ok"] += 1  # cuenta ambos
                        if not lec.ejercicios_relacionados.filter(id=ej.id).exists():
                            lec.ejercicios_relacionados.add(ej)
                            stats["m2m_add"] += 1
                        status = "OK" if created else "SKIP"
                        print(f"         [{status}] {ej_titulo[:55]}")

            # 4) Eliminar evaluaciones con tipo='modulo' (inválido)
            print("\n3) Eliminando evaluaciones inválidas (tipo='modulo')...")
            evals_mod = EvaluacionCurso.objects.filter(curso=curso, tipo="modulo")
            for ev in evals_mod:
                print(f"   [DEL] id={ev.id} '{ev.titulo}'")
                ev.delete()
                stats["eval_deleted"] += 1

            # 5) Crear evaluación final
            print("\n4) Creando evaluación final...")
            eval_final, created_ev = EvaluacionCurso.objects.get_or_create(
                curso=curso,
                titulo="Evaluación final — Ortografía Básica",
                defaults={
                    "descripcion": "Evaluación final del curso Ortografía Básica (A1).",
                    "tipo": "final",
                    "preguntas_por_evaluacion": 10,
                    "tiempo_limite": 30,
                    "puntaje_maximo": 100,
                    "intentos_permitidos": 1,
                },
            )
            stats["eval_ok"] += 1
            print(f"   [{'OK' if created_ev else 'SKIP'}] id={eval_final.id} '{eval_final.titulo}'")

            for i, (enun, opcs, resp) in enumerate(PREGUNTAS_FINALES, start=1):
                preg, created_p = PreguntaEvaluacion.objects.get_or_create(
                    evaluacion=eval_final,
                    orden=i,
                    defaults={
                        "enunciado": enun,
                        "tipo": "multiple",
                        "opciones": opcs,
                        "respuesta_correcta": resp,
                        "puntaje": 10,
                    },
                )
                stats["preg_ok"] += 1

            # 6) Recalcular metadatos del curso
            print("\n5) Recalculando metadatos del curso...")
            lecs = Leccion.objects.filter(modulo__curso=curso)
            total_min = lecs.aggregate(s=Sum("duracion_estimada"))["s"] or 0
            total_pts = lecs.aggregate(s=Sum("puntos"))["s"] or 0
            horas = round(total_min / 60)
            print(f"   duracion_estimada: {curso.duracion_estimada} → {horas} h ({total_min} min)")
            print(f"   puntos_totales:    {curso.puntos_totales} → {total_pts}")
            curso.duracion_estimada = horas
            curso.puntos_totales = total_pts
            curso.save()

            if not aplicar:
                transaction.set_rollback(True)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback; traceback.print_exc()
        raise

    print("\n" + "=" * 70)
    print("RESUMEN")
    print("=" * 70)
    print(f"  Lecciones limpiadas (M2M):  {stats['lec_cleaned']}")
    print(f"  M2M desenlazados:           {stats['m2m_cleared']}")
    print(f"  Módulos renombrados:        {stats['mod_ok']}")
    print(f"  Lecciones reescritas:       {stats['lec_ok']}")
    print(f"  Ejercicios A1 (creados+skip): {stats['ej_ok']}")
    print(f"  Vínculos M2M nuevos:        {stats['m2m_add']}")
    print(f"  Evaluaciones eliminadas:    {stats['eval_deleted']}")
    print(f"  Evaluación final:           {stats['eval_ok']}")
    print(f"  Preguntas creadas:          {stats['preg_ok']}")
    if not aplicar:
        print("\n[DRY-RUN] Transacción revertida. Ejecuta con --apply para persistir.")


if __name__ == "__main__":
    run()