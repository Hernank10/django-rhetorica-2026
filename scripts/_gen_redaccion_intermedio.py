# scripts/_gen_redaccion_intermedio.py
# Reescribe Course 16 "Redacción" con contenido real A2/B1 ligero.
# Idempotente. Dry-run por defecto.
# Uso:
#   python scripts\_gen_redaccion_intermedio.py           # dry-run
#   python scripts\_gen_redaccion_intermedio.py --apply   # aplica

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

Curso                = apps.get_model("core", "Curso")
Modulo               = apps.get_model("core", "Modulo")
Leccion              = apps.get_model("core", "Leccion")
EjercicioLinguistico = apps.get_model("core", "EjercicioLinguistico")
EvaluacionCurso      = apps.get_model("core", "EvaluacionCurso")
PreguntaEvaluacion   = apps.get_model("core", "PreguntaEvaluacion")

CURSO_ID = 16


def mc(enunciado, opciones, correcta, retro, pista):
    return {
        "enunciado": enunciado,
        "opciones": opciones,
        "respuesta_correcta": correcta,
        "retroalimentacion_adaptativa": retro,
        "pista": pista,
    }


MODULOS = [
    # ============ MÓDULO 1: El párrafo ============
    {
        "orden": 1,
        "titulo": "El párrafo",
        "descripcion": "Idea principal, oraciones de apoyo y conectores básicos.",
        "lecciones": [
            {
                "orden": 1, "titulo": "La idea principal", "tipo": "teoria",
                "contenido": (
                    "<h2>La idea principal</h2>"
                    "<p>La <b>idea principal</b> es la idea central que organiza un párrafo. "
                    "Suele estar al inicio (oración temática) y las demás oraciones la "
                    "desarrollan, explican o ejemplifican.</p>"
                    "<p>Ejemplo: «El sol brilla. Hace calor. Es verano». La idea principal es "
                    "<i>es verano</i>; las otras son detalles que la apoyan.</p>"
                ),
                "ejercicios": [
                    ("Idea principal: definición",
                     mc("¿Qué es la idea principal de un párrafo?",
                        ["La primera palabra", "La idea central que organiza el párrafo",
                         "El ejemplo final"], "La idea central que organiza el párrafo",
                        "La idea principal es la idea central que estructura el párrafo.",
                        "Es la idea que aglutina todo el párrafo.")),
                    ("Idea principal: 'es verano'",
                     mc("En «El sol brilla. Hace calor. Es verano», ¿cuál es la idea principal?",
                        ["El sol brilla", "Hace calor", "Es verano"], "Es verano",
                        "'Es verano' engloba los otros dos datos.",
                        "Es la idea general que explica el resto.")),
                    ("Idea principal: posición",
                     mc("¿Dónde suele ir la idea principal?",
                        ["Al final del párrafo", "Al inicio del párrafo", "En cualquier lugar"],
                        "Al inicio del párrafo",
                        "La oración temática suele abrir el párrafo.",
                        "Lo primero que se lee.")),
                ],
            },
            {
                "orden": 2, "titulo": "Oraciones de apoyo", "tipo": "teoria",
                "contenido": (
                    "<h2>Oraciones de apoyo</h2>"
                    "<p>Las <b>oraciones de apoyo</b> explican, ejemplifican o desarrollan la "
                    "idea principal.</p>"
                    "<p>Un párrafo típico tiene <b>1 idea principal</b> + <b>2-4 oraciones "
                    "de apoyo</b>.</p>"
                    "<p>No deben introducir ideas completamente nuevas (eso rompe la unidad "
                    "del párrafo).</p>"
                ),
                "ejercicios": [
                    ("Oraciones de apoyo: función",
                     mc("¿Qué hacen las oraciones de apoyo?",
                        ["Introducir ideas nuevas", "Explicar o ejemplificar la idea principal",
                         "Cerrar el texto"], "Explicar o ejemplificar la idea principal",
                        "Apoyan la idea principal.",
                        "Desarrollan la idea principal.")),
                    ("Oraciones de apoyo: cuántas",
                     mc("Un párrafo típico tiene…",
                        ["1 oración de apoyo", "2-4 oraciones de apoyo", "10 oraciones de apoyo"],
                        "2-4 oraciones de apoyo",
                        "Suelen ser 2-4 oraciones de apoyo.",
                        "Pocas, ni una ni diez.")),
                    ("Oraciones de apoyo: qué NO",
                     mc("¿Qué NO debe hacer una oración de apoyo?",
                        ["Ejemplificar la idea principal", "Explicar la idea principal",
                         "Introducir un tema completamente nuevo"],
                        "Introducir un tema completamente nuevo",
                        "Las ideas nuevas rompen la unidad del párrafo.",
                        "No debe desviarse del tema.")),
                ],
            },
            {
                "orden": 3, "titulo": "Conectores básicos", "tipo": "practica",
                "contenido": (
                    "<h2>Conectores básicos</h2>"
                    "<p>Los <b>conectores</b> unen oraciones y párrafos:</p>"
                    "<ul>"
                    "<li><b>Adición</b>: además, también, y, incluso.</li>"
                    "<li><b>Contraste</b>: pero, sin embargo, aunque, no obstante.</li>"
                    "<li><b>Causa</b>: porque, ya que, puesto que.</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Conector de adición",
                     mc("¿Cuál es un conector de adición?",
                        ["además", "pero", "porque"], "además",
                        "'Además' suma información.",
                        "Añade algo más.")),
                    ("Conector de contraste",
                     mc("¿Cuál es un conector de contraste?",
                        ["además", "pero", "porque"], "pero",
                        "'Pero' introduce una oposición.",
                        "Indica oposición.")),
                    ("Conector de causa",
                     mc("¿Cuál es un conector de causa?",
                        ["además", "pero", "porque"], "porque",
                        "'Porque' introduce la causa.",
                        "Responde a '¿por qué?'.")),
                ],
            },
        ],
    },
    # ============ MÓDULO 2: Tipos de texto ============
    {
        "orden": 2,
        "titulo": "Tipos de texto",
        "descripcion": "Narrativo, descriptivo y expositivo.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Texto narrativo", "tipo": "teoria",
                "contenido": (
                    "<h2>Texto narrativo</h2>"
                    "<p>El <b>texto narrativo</b> cuenta una historia con personajes, acciones "
                    "y un orden temporal.</p>"
                    "<p>Elementos: narrador, personajes, trama, espacio, tiempo.</p>"
                    "<p>Ejemplos: cuento, novela, fábula, noticia.</p>"
                ),
                "ejercicios": [
                    ("Narrativo: qué cuenta",
                     mc("Un texto narrativo…",
                        ["describe algo", "cuenta una historia", "explica un tema"],
                        "cuenta una historia",
                        "La narración cuenta una historia.",
                        "Tiene personajes y trama.")),
                    ("Narrativo: ejemplo",
                     mc("¿Cuál es un ejemplo de texto narrativo?",
                        ["un cuento", "una receta", "una enciclopedia"], "un cuento",
                        "El cuento es narrativo: cuenta una historia.",
                        "Género breve de ficción.")),
                    ("Narrativo: elemento",
                     mc("¿Qué elemento es propio de la narración?",
                        ["personajes", "fórmulas", "estadísticas"], "personajes",
                        "Los personajes son propios de la narración.",
                        "Seres que actúan en la historia.")),
                ],
            },
            {
                "orden": 2, "titulo": "Texto descriptivo", "tipo": "teoria",
                "contenido": (
                    "<h2>Texto descriptivo</h2>"
                    "<p>El <b>texto descriptivo</b> describe cómo es algo: una persona, un lugar, "
                    "un objeto, un proceso.</p>"
                    "<p>Puede ser <b>objetivo</b> (datos) o <b>subjetivo</b> (sensaciones).</p>"
                    "<p>Ejemplo: «La casa era grande y luminosa».</p>"
                ),
                "ejercicios": [
                    ("Descriptivo: qué hace",
                     mc("Un texto descriptivo…",
                        ["cuenta una historia", "describe cómo es algo", "explica un tema"],
                        "describe cómo es algo",
                        "La descripción dice cómo es algo.",
                        "Pinta con palabras.")),
                    ("Descriptivo: ejemplo",
                     mc("¿Cuál es una descripción?",
                        ["«La casa era grande y luminosa»", "«Juan llegó tarde»",
                         "«El agua hierve a 100 °C»"], "«La casa era grande y luminosa»",
                        "Describe cómo es la casa.",
                        "Dice cómo es algo.")),
                    ("Descriptivo: objetivo o subjetivo",
                     mc("La descripción puede ser…",
                        ["objetiva o subjetiva", "solo objetiva", "solo subjetiva"],
                        "objetiva o subjetiva",
                        "Puede basarse en datos (objetiva) o en sensaciones (subjetiva).",
                        "Depende del punto de vista.")),
                ],
            },
            {
                "orden": 3, "titulo": "Texto expositivo", "tipo": "practica",
                "contenido": (
                    "<h2>Texto expositivo</h2>"
                    "<p>El <b>texto expositivo</b> explica un tema de forma clara y ordenada. "
                    "No opina, informa.</p>"
                    "<p>Ejemplos: artículo de enciclopedia, manual, noticia explicativa.</p>"
                    "<p>Debe ser <b>claro</b>, <b>ordenado</b> y <b>objetivo</b>.</p>"
                ),
                "ejercicios": [
                    ("Expositivo: qué hace",
                     mc("Un texto expositivo…",
                        ["cuenta una historia", "describe algo", "explica un tema"],
                        "explica un tema",
                        "El texto expositivo explica un tema.",
                        "Informa de forma clara.")),
                    ("Expositivo: ejemplo",
                     mc("¿Cuál es un ejemplo de texto expositivo?",
                        ["un artículo de enciclopedia", "un poema", "una novela"],
                        "un artículo de enciclopedia",
                        "La enciclopedia expone información objetiva.",
                        "Fuente de consulta.")),
                    ("Expositivo: debe ser",
                     mc("El texto expositivo debe ser…",
                        ["claro y objetivo", "emotivo", "confuso"], "claro y objetivo",
                        "La exposición busca claridad y objetividad.",
                        "Sin opiniones.")),
                ],
            },
        ],
    },
    # ============ MÓDULO 3: Coherencia y cohesión ============
    {
        "orden": 3,
        "titulo": "Coherencia y cohesión",
        "descripcion": "Unidad de sentido, conectores lógicos y sustituciones.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Coherencia textual", "tipo": "teoria",
                "contenido": (
                    "<h2>Coherencia textual</h2>"
                    "<p>La <b>coherencia</b> es la unidad de sentido del texto: todas las ideas "
                    "están relacionadas y se organizan en un orden lógico.</p>"
                    "<p>Un texto incoherente mezcla ideas sin conexión, salta de un tema a otro "
                    "sin transición.</p>"
                ),
                "ejercicios": [
                    ("Coherencia: definición",
                     mc("La coherencia textual es…",
                        ["la unidad de sentido del texto", "la longitud del texto",
                         "el número de párrafos"], "la unidad de sentido del texto",
                        "Coherencia = todas las ideas tienen relación.",
                        "Unidad de sentido.")),
                    ("Incoherencia: qué es",
                     mc("Un texto incoherente…",
                        ["mezcla ideas sin conexión", "es muy corto", "usa muchas comas"],
                        "mezcla ideas sin conexión",
                        "La incoherencia es falta de relación entre ideas.",
                        "Salta de tema en tema.")),
                    ("Coherencia: qué ayuda",
                     mc("¿Qué ayuda a la coherencia?",
                        ["un orden lógico de las ideas", "las mayúsculas", "los puntos suspensivos"],
                        "un orden lógico de las ideas",
                        "El orden lógico es clave para la coherencia.",
                        "Organización del texto.")),
                ],
            },
            {
                "orden": 2, "titulo": "Conectores lógicos", "tipo": "teoria",
                "contenido": (
                    "<h2>Conectores lógicos</h2>"
                    "<p>Los <b>conectores lógicos</b> guían el razonamiento del lector:</p>"
                    "<ul>"
                    "<li><b>Orden</b>: primero, luego, finalmente.</li>"
                    "<li><b>Consecuencia</b>: por lo tanto, en consecuencia.</li>"
                    "<li><b>Ejemplo</b>: por ejemplo, así.</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Consecuencia",
                     mc("¿Cuál es un conector de consecuencia?",
                        ["primero", "por lo tanto", "por ejemplo"], "por lo tanto",
                        "'Por lo tanto' introduce consecuencia.",
                        "Indica resultado.")),
                    ("Orden",
                     mc("¿Cuál es un conector de orden?",
                        ["primero", "por lo tanto", "por ejemplo"], "primero",
                        "'Primero' ordena el discurso.",
                        "Indica secuencia.")),
                    ("Ejemplo",
                     mc("¿Cuál es un conector de ejemplo?",
                        ["primero", "por lo tanto", "por ejemplo"], "por ejemplo",
                        "'Por ejemplo' introduce un ejemplo.",
                        "Pone un caso concreto.")),
                ],
            },
            {
                "orden": 3, "titulo": "Referencias y sustituciones", "tipo": "practica",
                "contenido": (
                    "<h2>Referencias y sustituciones</h2>"
                    "<p>Para evitar repeticiones, se usan <b>sustituciones</b>:</p>"
                    "<ul>"
                    "<li><b>Pronombres</b>: Juan llegó. Él estaba cansado.</li>"
                    "<li><b>Sinónimos</b>: La casa es grande. La vivienda tiene dos pisos.</li>"
                    "<li><b>Elipsis</b>: Juan come pan y [Juan] bebe agua.</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Sustitución: pronombre",
                     mc("En «Juan llegó. Él estaba cansado», 'él' se refiere a…",
                        ["Juan", "el cansancio", "otra persona"], "Juan",
                        "'Él' sustituye a Juan.",
                        "El sujeto anterior.")),
                    ("Sustitución: sinónimo",
                     mc("Un sinónimo es un tipo de…",
                        ["sustitución léxica", "conector", "puntuación"], "sustitución léxica",
                        "Los sinónimos son sustituciones léxicas.",
                        "Cambia la palabra.")),
                    ("Sustitución: para qué",
                     mc("Las sustituciones evitan…",
                        ["las repeticiones", "los conectores", "la puntuación"],
                        "las repeticiones",
                        "Sustituir evita repetir la misma palabra.",
                        "No repetir.")),
                ],
            },
        ],
    },
    # ============ MÓDULO 4: Estilo y revisión ============
    {
        "orden": 4,
        "titulo": "Estilo y revisión",
        "descripcion": "Claridad, concisión, revisión y registro.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Claridad y concisión", "tipo": "teoria",
                "contenido": (
                    "<h2>Claridad y concisión</h2>"
                    "<p><b>Claridad</b>: el lector entiende el texto con una sola lectura.</p>"
                    "<p><b>Concisión</b>: decir lo máximo con las mínimas palabras.</p>"
                    "<p>Ejemplo: «Vendrá mañana» (conciso) mejor que «Va a venir mañana» "
                    "(más largo sin aportar nada).</p>"
                ),
                "ejercicios": [
                    ("Claridad: qué es",
                     mc("Un texto claro…",
                        ["se entiende fácilmente", "es muy largo", "usa muchas palabras raras"],
                        "se entiende fácilmente",
                        "La claridad busca comprensión inmediata.",
                        "Fácil de entender.")),
                    ("Concisión: qué es",
                     mc("La concisión es…",
                        ["decir mucho con pocas palabras", "escribir mucho",
                         "usar palabras complicadas"],
                        "decir mucho con pocas palabras",
                        "Concisión = máximo contenido, mínimo texto.",
                        "Breve y completo.")),
                    ("Concisión: comparación",
                     mc("¿Cuál es más conciso?",
                        ["Vendrá mañana", "Va a venir mañana", "Tiene previsto venir mañana"],
                        "Vendrá mañana",
                        "«Vendrá» es más breve que «va a venir».",
                        "El más corto sin perder sentido.")),
                ],
            },
            {
                "orden": 2, "titulo": "Revisión de textos", "tipo": "practica",
                "contenido": (
                    "<h2>Revisión de textos</h2>"
                    "<p>Revisar es un paso clave de la escritura. Se revisa:</p>"
                    "<ul>"
                    "<li><b>Estructura global</b>: ¿tiene sentido el conjunto?</li>"
                    "<li><b>Ortografía y gramática</b>: ¿hay errores?</li>"
                    "<li><b>Coherencia</b>: ¿las ideas se relacionan?</li>"
                    "<li><b>Estilo</b>: ¿es claro y conciso?</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Revisión: qué comprobar",
                     mc("Al revisar un texto, hay que comprobar…",
                        ["ortografía, gramática y coherencia", "solo la ortografía",
                         "solo la puntuación"], "ortografía, gramática y coherencia",
                        "La revisión completa incluye ortografía, gramática y coherencia.",
                        "Varios niveles.")),
                    ("Revisión: qué primero",
                     mc("¿Qué conviene revisar primero?",
                        ["la estructura global", "los acentos", "las comillas"],
                        "la estructura global",
                        "Primero el conjunto, luego el detalle.",
                        "Lo más general.")),
                    ("Revisión: cuántas veces",
                     mc("¿Cuántas veces conviene revisar un texto?",
                        ["ninguna", "al menos dos", "más de veinte"], "al menos dos",
                        "Dos pasadas: una global, otra detallada.",
                        "Más de una.")),
                ],
            },
            {
                "orden": 3, "titulo": "Registro formal e informal", "tipo": "teoria",
                "contenido": (
                    "<h2>Registro formal e informal</h2>"
                    "<p>El <b>registro</b> es el nivel de formalidad del texto:</p>"
                    "<ul>"
                    "<li><b>Formal</b>: «Le saludo atentamente». Contextos oficiales, "
                    "académicos, profesionales.</li>"
                    "<li><b>Informal</b>: «¿Qué tal?». Contextos familiares, amigos, redes.</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Registro: formal",
                     mc("El registro formal se usa…",
                        ["en contextos oficiales", "solo con amigos", "en chats"],
                        "en contextos oficiales",
                        "El registro formal se usa en contextos oficiales.",
                        "Trabajo, cartas formales.")),
                    ("Registro: informal",
                     mc("¿Cuál es un ejemplo de registro informal?",
                        ["«Le saludo atentamente»", "«¿Qué tal?»", "«Atentamente»"],
                        "«¿Qué tal?»",
                        "«¿Qué tal?» es informal.",
                        "Lenguaje cotidiano.")),
                    ("Registro: formal ejemplo",
                     mc("¿Cuál es un ejemplo de registro formal?",
                        ["«Le saludo atentamente»", "«¿Qué pasa?»", "«Hola tío»"],
                        "«Le saludo atentamente»",
                        "«Le saludo atentamente» es formal.",
                        "Cortesía formal.")),
                ],
            },
        ],
    },
]


PREGUNTAS_FINALES = [
    ("¿Qué es la idea principal de un párrafo?",
     ["La primera palabra", "La idea central que organiza el párrafo", "El ejemplo final"],
     "La idea central que organiza el párrafo"),
    ("¿Qué hacen las oraciones de apoyo?",
     ["Introducir ideas nuevas", "Explicar o ejemplificar la idea principal", "Cerrar el texto"],
     "Explicar o ejemplificar la idea principal"),
    ("¿Cuál es un conector de adición?",
     ["además", "pero", "porque"], "además"),
    ("Un texto narrativo…",
     ["describe algo", "cuenta una historia", "explica un tema"], "cuenta una historia"),
    ("Un texto expositivo…",
     ["cuenta una historia", "describe algo", "explica un tema"], "explica un tema"),
    ("La coherencia textual es…",
     ["la unidad de sentido del texto", "la longitud del texto", "el número de párrafos"],
     "la unidad de sentido del texto"),
    ("¿Cuál es un conector de consecuencia?",
     ["primero", "por lo tanto", "por ejemplo"], "por lo tanto"),
    ("En «Juan llegó. Él estaba cansado», 'él' se refiere a…",
     ["Juan", "el cansancio", "otra persona"], "Juan"),
    ("La concisión es…",
     ["decir mucho con pocas palabras", "escribir mucho", "usar palabras complicadas"],
     "decir mucho con pocas palabras"),
    ("El registro formal se usa…",
     ["en contextos oficiales", "solo con amigos", "en chats"], "en contextos oficiales"),
]


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== REWRITE REDACCIÓN  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

    curso = Curso.objects.filter(id=CURSO_ID).first()
    if not curso:
        print(f"[ERROR] Curso id={CURSO_ID} no existe")
        return
    print(f"Curso: id={curso.id} '{curso.titulo}'\n")

    stats = {"m2m_cleared": 0, "lec_cleaned": 0, "mod_ok": 0, "lec_ok": 0,
             "ej_ok": 0, "m2m_add": 0, "eval_deleted": 0, "eval_ok": 0, "preg_ok": 0}

    try:
        with transaction.atomic():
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
                    lec.duracion_estimada = 20
                    lec.puntos = 100
                    lec.save()
                    stats["lec_ok"] += 1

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
                        if created:
                            stats["ej_ok"] += 1
                        if not lec.ejercicios_relacionados.filter(id=ej.id).exists():
                            lec.ejercicios_relacionados.add(ej)
                            stats["m2m_add"] += 1
                        print(f"         [{'OK' if created else 'SKIP'}] {ej_titulo[:55]}")

            print("\n3) Eliminando evaluaciones inválidas (tipo='modulo')...")
            for ev in EvaluacionCurso.objects.filter(curso=curso, tipo="modulo"):
                print(f"   [DEL] id={ev.id} '{ev.titulo}'")
                ev.delete()
                stats["eval_deleted"] += 1

            print("\n4) Creando evaluación final...")
            eval_final, created_ev = EvaluacionCurso.objects.get_or_create(
                curso=curso,
                titulo="Evaluación final — Redacción Intermedia",
                defaults={
                    "descripcion": "Evaluación final del curso Redacción (nivel intermedio).",
                    "tipo": "final",
                    "preguntas_por_evaluacion": 10,
                    "tiempo_limite": 30,
                    "puntaje_maximo": 100,
                    "intentos_permitidos": 1,
                },
            )
            if created_ev:
                stats["eval_ok"] += 1
            print(f"   [{'OK' if created_ev else 'SKIP'}] id={eval_final.id} '{eval_final.titulo}'")

            for i, (enun, opcs, resp) in enumerate(PREGUNTAS_FINALES, start=1):
                preg, created_p = PreguntaEvaluacion.objects.get_or_create(
                    evaluacion=eval_final, orden=i,
                    defaults={
                        "enunciado": enun, "tipo": "multiple",
                        "opciones": opcs, "respuesta_correcta": resp, "puntaje": 10,
                    },
                )
                if created_p:
                    stats["preg_ok"] += 1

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
    print(f"  Lecciones limpiadas (M2M):   {stats['lec_cleaned']}")
    print(f"  M2M desenlazados:            {stats['m2m_cleared']}")
    print(f"  Módulos renombrados:         {stats['mod_ok']}")
    print(f"  Lecciones reescritas:        {stats['lec_ok']}")
    print(f"  Ejercicios A1 creados:       {stats['ej_ok']}")
    print(f"  Vínculos M2M nuevos:         {stats['m2m_add']}")
    print(f"  Evaluaciones eliminadas:     {stats['eval_deleted']}")
    print(f"  Evaluación final:            {stats['eval_ok']}")
    print(f"  Preguntas creadas:           {stats['preg_ok']}")
    if not aplicar:
        print("\n[DRY-RUN] Transacción revertida. Ejecuta con --apply para persistir.")


if __name__ == "__main__":
    run()