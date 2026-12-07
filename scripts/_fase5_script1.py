"""
Fase 5 - Script 1: anade 22 tecnicas (79-100) y 2 textos (11, 12) a los JSON existentes.
Solo escribe JSON. NO ejecuta seeds.
"""
import json
from pathlib import Path

NUEVAS_TECNICAS = [
    # ─── P1 Localizacion (6 nuevas: 79-84) ───
    {
        "numero": 79, "proceso": "P1", "nivel_mcer": "A1",
        "titulo": "Localizar las palabras que indican cantidad (mucho, poco)",
        "teoria": "En los textos, la cantidad se indica con palabras como 'mucho', 'poco', 'bastante', 'varios', 'ninguno', 'algunos'. Localizarlas ayuda a comprender la magnitud de lo que se describe.",
        "explicacion": "Busca las palabras de cantidad en el texto. Preguntate: se refieren a algo contable (muchos libros) o incontable (mucha agua)? La cantidad puede ser exacta o aproximada.",
        "regla": "Las palabras de cantidad (mucho, poco, bastante, varios) indican la magnitud de lo descrito.",
        "ejemplo_correcto": "En 'Habia muchos pajaros en el arbol', 'muchos' indica cantidad.",
        "ejemplo_incorrecto": "Decir que 'muchos' es un color. 'Muchos' es una palabra de cantidad.",
    },
    {
        "numero": 80, "proceso": "P1", "nivel_mcer": "A2",
        "titulo": "Localizar las palabras que indican negacion",
        "teoria": "La negacion se expresa con palabras como 'no', 'nunca', 'nadie', 'nada', 'ninguno', 'tampoco'. Localizarlas es basico para comprender el sentido de una oracion.",
        "explicacion": "Busca las palabras de negacion. La negacion puede ser total (nunca, nadie, nada) o parcial (no siempre, no todos). Identificar su alcance es clave.",
        "regla": "Las palabras de negacion (no, nunca, nadie, nada) invierten el sentido de la oracion.",
        "ejemplo_correcto": "En 'Nunca he visto la nieve', 'nunca' indica negacion total.",
        "ejemplo_incorrecto": "Decir que 'nunca' indica tiempo pasado. 'Nunca' es una palabra de negacion (con valor temporal).",
    },
    {
        "numero": 81, "proceso": "P1", "nivel_mcer": "B1",
        "titulo": "Localizar la tesis en un texto expositivo",
        "teoria": "En los textos expositivos, la tesis es la idea central que el autor desarrolla. A diferencia de la idea principal del parrafo, la tesis abarca todo el texto.",
        "explicacion": "Lee el texto completo. Preguntate: cual es la afirmacion que se sostiene en todo el texto? Suele estar en la introduccion o en la conclusion, y los parrafos intermedios la desarrollan.",
        "regla": "La tesis es la afirmacion central que abarca todo el texto expositivo.",
        "ejemplo_correcto": "En un texto sobre el reciclaje, la tesis es 'el reciclaje es esencial para la sostenibilidad'.",
        "ejemplo_incorrecto": "Decir que la tesis es un dato del texto. La tesis es la idea central, no un dato especifico.",
    },
    {
        "numero": 82, "proceso": "P1", "nivel_mcer": "B2",
        "titulo": "Localizar el contraargumento en un texto argumentativo",
        "teoria": "En los textos argumentativos, el autor presenta su tesis y tambien reconoce (o refuta) los contraargumentos: las razones de quien piensa distinto. Localizarlos es esencial para entender la estructura del debate.",
        "explicacion": "Busca expresiones como 'sin embargo', 'algunos sostienen que', 'por el contrario', 'no obstante'. Esas introducen el contraargumento. La refutacion suele seguir.",
        "regla": "El contraargumento es la razon del que piensa distinto, introducida por 'sin embargo', 'no obstante' o 'por el contrario'.",
        "ejemplo_correcto": "En 'Algunos sostienen que la IA destruira empleos. Sin embargo, otros datos muestran...', el contraargumento es 'la IA destruira empleos'.",
        "ejemplo_incorrecto": "Decir que el contraargumento es la tesis del autor. El contraargumento es la postura opuesta.",
    },
    {
        "numero": 83, "proceso": "P1", "nivel_mcer": "C1",
        "titulo": "Localizar la fuente primaria vs secundaria en un texto academico",
        "teoria": "En los textos academicos, las fuentes primarias son las originales (un estudio, un documento historico, una entrevista); las secundarias son las que interpretan las primarias (un articulo de revision, una enciclopedia).",
        "explicacion": "Busca como se cita la fuente: si es un estudio original ('un estudio de la Universidad X'), es primaria; si es un resumen ('segun el informe de', 'como senala el articulo'), es secundaria.",
        "regla": "Fuente primaria = original; fuente secundaria = interpreta o resume la primaria.",
        "ejemplo_correcto": "En 'Un estudio de la Universidad de Lund (2023) encontro que...', la fuente es primaria (el estudio original).",
        "ejemplo_incorrecto": "Decir que 'segun Wikipedia' es fuente primaria. Wikipedia es secundaria (resume fuentes primarias).",
    },
    {
        "numero": 84, "proceso": "P1", "nivel_mcer": "C2",
        "titulo": "Localizar la falacia en un discurso",
        "teoria": "En los discursos argumentativos, las falacias son razonamientos incorrectos que parecen validos. Localizarlas es esencial para evaluar criticamente el discurso.",
        "explicacion": "Busca los patrones tipicos de falacia: ataque personal (ad hominem), falso dilema, generalizacion, apelacion a la emocion. Identifica la conclusion que se quiere sostener y el razonamiento que la sostiene.",
        "regla": "La falacia se reconoce por el patron incorrecto del razonamiento: ataque personal, falso dilema, generalizacion.",
        "ejemplo_correcto": "En 'No escuches a Juan sobre economia: es un fracasado', hay una falacia ad hominem: se ataca a la persona, no al argumento.",
        "ejemplo_incorrecto": "Aceptar la conclusion porque el argumento suena convincente. La falacia no se detecta por el sonido, sino por el patron.",
    },
    # ─── P2 Inferencia (5 nuevas: 85-89) ───
    {
        "numero": 85, "proceso": "P2", "nivel_mcer": "A1",
        "titulo": "Inferir si una accion es buena o mala",
        "teoria": "En los textos narrativos, las acciones de los personajes pueden ser buenas o malas segun su efecto en los demas. Inferir su valoracion es basico para comprender la historia.",
        "explicacion": "Observa la accion del personaje. Preguntate: ayuda o daña a otros? Respeta o viola las normas? La valoracion se infiere del contexto y de las consecuencias.",
        "regla": "Una accion es buena si ayuda a otros; es mala si les daña sin justificacion.",
        "ejemplo_correcto": "En 'Ana compartio su almuerzo con su amigo', la accion es buena: ayuda a otro.",
        "ejemplo_incorrecto": "Decir que la accion es buena porque Ana es la protagonista. El valor se infiere de la accion, no del personaje.",
    },
    {
        "numero": 86, "proceso": "P2", "nivel_mcer": "A2",
        "titulo": "Inferir el oficio de un personaje por sus herramientas",
        "teoria": "En los textos narrativos, el oficio de un personaje se infiere por las herramientas que usa, el lugar donde esta y las acciones que realiza.",
        "explicacion": "Identifica las herramientas y acciones del personaje. Preguntate: quien usa esas herramientas? Un martillo sugiere carpintero; un estetoscopio, medico; una batuta, director de orquesta.",
        "regla": "El oficio se infiere por las herramientas, el lugar y las acciones del personaje.",
        "ejemplo_correcto": "En 'Marta tomo el estetoscopio y ausculto al paciente', se infiere que Marta es medica.",
        "ejemplo_incorrecto": "Decir que Marta es profesora porque esta en un edificio. El estetoscopio y la auscultacion indican medicina.",
    },
    {
        "numero": 87, "proceso": "P2", "nivel_mcer": "B1",
        "titulo": "Inferir la causa de un fenomeno natural",
        "teoria": "En los textos divulgativos, las causas de los fenomenos naturales (lluvia, terremotos, eclipses) no siempre se declaran: se infieren de los datos y del conocimiento del mundo.",
        "explicacion": "Identifica el fenomeno. Preguntate: que factores podrian explicarlo? Que datos del texto apuntan a una causa? La causa se infiere de la relacion entre fenomeno y contexto.",
        "regla": "La causa de un fenomeno natural se infiere de los datos y del conocimiento del mundo.",
        "ejemplo_correcto": "En 'El cielo se cubrio de nubes negras y empezo a llover', se infiere que la causa de la lluvia son las nubes cargadas de agua.",
        "ejemplo_incorrecto": "Decir que la lluvia no tiene causa. Todo fenomeno natural tiene una causa fisica.",
    },
    {
        "numero": 88, "proceso": "P2", "nivel_mcer": "B2",
        "titulo": "Inferir la postura de un autor por sus ejemplos",
        "teoria": "En los textos argumentativos, la seleccion de ejemplos revela la postura del autor: si elige ejemplos positivos, apoya; si elige negativos, critica.",
        "explicacion": "Observa los ejemplos que el autor elige. Preguntate: son favorables o desfavorables al tema? La seleccion revela su postura, aunque no la declare explicitamente.",
        "regla": "La postura del autor se infiere de la seleccion de ejemplos (favorables o desfavorables).",
        "ejemplo_correcto": "En un articulo sobre una empresa que solo cita casos de exito, se infiere una postura favorable.",
        "ejemplo_incorrecto": "Decir que el autor es neutral porque no opina. La seleccion de ejemplos ya revela una postura.",
    },
    {
        "numero": 89, "proceso": "P2", "nivel_mcer": "C1",
        "titulo": "Inferir el contexto historico de un texto",
        "teoria": "En los textos literarios e historicos, el contexto historico (epoca, lugar, conflicto) no siempre se declara: se infiere de los detalles (vestimenta, tecnologia, costumbres, referencias).",
        "explicacion": "Observa los detalles del texto: que tecnologia se menciona? Que costumbres? Hay referencias a guerras, inventos, movimientos? Esos detalles permiten ubicar el contexto historico.",
        "regla": "El contexto historico se infiere de los detalles: tecnologia, costumbres, referencias.",
        "ejemplo_correcto": "En un texto que menciona 'carrozas tiradas por caballos' y 'cartas escritas a mano', se infiere un contexto anterior al siglo XX.",
        "ejemplo_incorrecto": "Decir que no hay contexto historico porque no se dice la fecha. Los detalles permiten inferirlo.",
    },
    # ─── P3 Interpretacion (5 nuevas: 90-94) ───
    {
        "numero": 90, "proceso": "P3", "nivel_mcer": "A1",
        "titulo": "Reconocer el personaje que habla en un dialogo",
        "teoria": "En los dialogos, los personajes alternan turnos de palabra. Reconocer quien habla en cada momento es basico para comprender la conversacion.",
        "explicacion": "Fijate en los verbos de habla ('dijo', 'respondio', 'pregunto') y en los guiones de dialogo. Cada intervencion pertenece a un personaje. Si no esta claro, el contexto lo indica.",
        "regla": "El personaje que habla se reconoce por los verbos de habla y los guiones de dialogo.",
        "ejemplo_correcto": "En 'Marta dijo: -Voy a la playa. -Yo tambien -respondio Juan', Marta habla primero; Juan responde.",
        "ejemplo_incorrecto": "Decir que todo el dialogo es de Marta. El verbo 'respondio' indica que Juan es el segundo hablante.",
    },
    {
        "numero": 91, "proceso": "P3", "nivel_mcer": "A2",
        "titulo": "Reconocer el tipo de texto (cuento, noticia, poema, receta)",
        "teoria": "Cada tipo de texto tiene caracteristicas propias: el cuento narra, la noticia informa, el poema expresa emociones con ritmo, la receta instruye. Reconocerlas ayuda a comprender el texto.",
        "explicacion": "Observa la forma y el contenido. Hay narracion con personajes? Es un cuento. Hay datos y fecha? Es una noticia. Hay versos y rima? Es un poema. Hay ingredientes y pasos? Es una receta.",
        "regla": "El tipo de texto se reconoce por sus caracteristicas formales y de contenido.",
        "ejemplo_correcto": "En 'Habia una vez un dragon...', el texto es un cuento por la formula inicial y la narracion.",
        "ejemplo_incorrecto": "Decir que es una noticia porque tiene personajes. Los personajes de ficcion indican cuento, no noticia.",
    },
    {
        "numero": 92, "proceso": "P3", "nivel_mcer": "B1",
        "titulo": "Interpretar el titulo de un texto",
        "teoria": "El titulo anticipa el tema, la tesis o una metafora del contenido. Interpretarlo ayuda a construir el sentido global del texto.",
        "explicacion": "Lee el titulo y preguntate: de que creo que va a tratar? Es literal o metaforico? Luego lee el texto y comprueba la relacion.",
        "regla": "El titulo puede anticipar el tema, la tesis o una metafora del texto.",
        "ejemplo_correcto": "En un texto titulado 'El precio de la fama', el titulo anticipa que se hablara de los costos (no monetarios) de ser famoso.",
        "ejemplo_incorrecto": "Decir que el titulo no tiene relacion porque es metaforico. Los titulos metaforicos tambien se relacionan con el contenido.",
    },
    {
        "numero": 93, "proceso": "P3", "nivel_mcer": "B2",
        "titulo": "Interpretar el punto de vista del narrador (avanzado)",
        "teoria": "El narrador puede ser interno (participa y dice 'yo'), externo (observa desde fuera), u omnisciente (sabe todo, incluso los pensamientos de los personajes). Interpretar su punto de vista condiciona lo que sabemos y como lo sabemos.",
        "explicacion": "Busca marcas del narrador: 'yo' (interno), tercera persona con acceso a pensamientos (omnisciente), tercera persona sin acceso (externo). El punto de vista condiciona la informacion disponible.",
        "regla": "Narrador interno = dice 'yo'; omnisciente = sabe todo; externo = solo observa.",
        "ejemplo_correcto": "En 'Maria penso que nunca lo lograria', el narrador es omnisciente: conoce los pensamientos de Maria.",
        "ejemplo_incorrecto": "Decir que el narrador es externo porque habla en tercera persona. Si conoce los pensamientos, es omnisciente.",
    },
    {
        "numero": 94, "proceso": "P3", "nivel_mcer": "C2",
        "titulo": "Interpretar el simbolismo de un color",
        "teoria": "En los textos literarios, los colores pueden tener un valor simbolico: el rojo puede representar pasion o peligro; el blanco, pureza o muerte; el negro, luto o misterio. Interpretarlo es parte de la lectura literaria avanzada.",
        "explicacion": "Identifica el color y observa como aparece. Preguntate: que emocion o idea evoca? Se repite? Esta asociado a un personaje o situacion? El simbolismo se construye por repeticion y contexto.",
        "regla": "El simbolismo del color se construye por su aparicion repetida y por el contexto de la historia.",
        "ejemplo_correcto": "En un cuento donde el vestido blanco de la novia se mancha de sangre, el blanco simboliza la pureza perdida.",
        "ejemplo_incorrecto": "Decir que el blanco solo significa 'color claro'. En literatura, los colores significan mas alla de su valor cromatico.",
    },
    # ─── P4 Analisis (6 nuevas: 95-100) ───
    {
        "numero": 95, "proceso": "P4", "nivel_mcer": "A1",
        "titulo": "Distinguir causa y consecuencia en una oracion",
        "teoria": "En una oracion, la causa es lo que provoca un hecho; la consecuencia es lo que resulta. Distinguirlas es basico para comprender relaciones logicas.",
        "explicacion": "Busca los conectores causales ('porque', 'ya que') y consecutivos ('por tanto', 'asi que'). La causa va introducida por 'porque'; la consecuencia por 'por tanto'.",
        "regla": "La causa responde a 'por que?'; la consecuencia responde a 'que paso como resultado?'.",
        "ejemplo_correcto": "En 'Llovio mucho, por tanto el suelo se mojo', la causa es la lluvia; la consecuencia, el suelo mojado.",
        "ejemplo_incorrecto": "Decir que el suelo mojado es la causa. El suelo mojado es la consecuencia de la lluvia.",
    },
    {
        "numero": 96, "proceso": "P4", "nivel_mcer": "A2",
        "titulo": "Distinguir informacion verdadera de falsa en un texto sencillo",
        "teoria": "En los textos, la informacion puede ser verdadera (verificable) o falsa (inventada, erronea). Distinguirlas es basico para no aceptar afirmaciones sin evidencia.",
        "explicacion": "Preguntate: la informacion se puede verificar? Hay una fuente? Contradice lo que ya sabes? Si no se puede verificar o contradice hechos conocidos, es falsa.",
        "regla": "La informacion verdadera es verificable; la falsa no se puede verificar o contradice hechos conocidos.",
        "ejemplo_correcto": "En 'El Sol sale por el este', la informacion es verdadera y verificable.",
        "ejemplo_incorrecto": "Aceptar como verdadera 'la Tierra es plana' porque aparece en un texto. La informacion contradice hechos cientificos.",
    },
    {
        "numero": 97, "proceso": "P4", "nivel_mcer": "B1",
        "titulo": "Identificar el argumento principal",
        "teoria": "En los textos argumentativos, el argumento principal es la razon mas fuerte que sostiene la tesis. Identificarlo permite comprender la logica del texto.",
        "explicacion": "Lee el texto y preguntate: cual es la razon mas importante que el autor da para sostener su tesis? Suele estar desarrollada con mas detalle o repetida.",
        "regla": "El argumento principal es la razon mas fuerte que sostiene la tesis.",
        "ejemplo_correcto": "En un texto que defiende el reciclaje, el argumento principal es 'el reciclaje reduce la contaminacion'.",
        "ejemplo_incorrecto": "Decir que el argumento principal es el primer dato del texto. El argumento principal es la razon central, no un dato cualquiera.",
    },
    {
        "numero": 98, "proceso": "P4", "nivel_mcer": "B2",
        "titulo": "Evaluar si una fuente es primaria o secundaria",
        "teoria": "En los textos academicos, las fuentes primarias son las originales (estudios, documentos, testimonios); las secundarias interpretan o resumen las primarias. Evaluar su tipo ayuda a juzgar la credibilidad.",
        "explicacion": "Preguntate: la fuente es el estudio original o un resumen de otro? Si cita el estudio directamente, es primaria; si lo resume, es secundaria.",
        "regla": "La fuente primaria es la original; la secundaria interpreta o resume la primaria.",
        "ejemplo_correcto": "En 'Un estudio de la Universidad de Oxford (2024) encontro...', la fuente es primaria.",
        "ejemplo_incorrecto": "Decir que 'segun Wikipedia' es fuente primaria. Wikipedia es secundaria.",
    },
    {
        "numero": 99, "proceso": "P4", "nivel_mcer": "C1",
        "titulo": "Detectar la falacia ad hominem",
        "teoria": "La falacia ad hominem ataca a la persona que sostiene un argumento en lugar de refutar el argumento mismo. Detectar esta falacia es esencial para la lectura critica.",
        "explicacion": "Preguntate: el autor refuta el argumento o ataca a quien lo sostiene? Si ataca a la persona (su caracter, su pasado, su apariencia), es ad hominem.",
        "regla": "La falacia ad hominem ataca a la persona, no al argumento.",
        "ejemplo_correcto": "En 'No escuches a Juan sobre economia: es un fracasado', hay ad hominem: se ataca a Juan, no a su argumento.",
        "ejemplo_incorrecto": "Decir que es una refutacion valida porque Juan es fracasado. El caracter de Juan no invalida su argumento.",
    },
    {
        "numero": 100, "proceso": "P4", "nivel_mcer": "C2",
        "titulo": "Evaluar la solidez de una definicion",
        "teoria": "En los textos academicos y filosoficos, las definiciones pueden ser solidas o debiles. Evaluar su solidez requiere atender a la claridad, la precision y la ausencia de circularidad.",
        "explicacion": "Preguntate: la definicion es clara? Precisa? No es circular (no define el termino con el mismo termino)? Una definicion solida delimita el concepto sin ambiguedad.",
        "regla": "Una definicion es solida si es clara, precisa y no circular.",
        "ejemplo_correcto": "'La justicia es la virtud de dar a cada uno lo que le corresponde' es una definicion solida: clara, precisa, no circular.",
        "ejemplo_incorrecto": "'La libertad es la condicion de ser libre' es una definicion circular: repite el termino sin definirlo.",
    },
]
# ═══════════════════════════════════════════════════════════════
# TEXTO 11 - A2, literario: "La receta de la abuela" (9 ejercicios)
# Cubre: 79, 80, 85, 86, 90, 91, 92, 95, 96
# ═══════════════════════════════════════════════════════════════
TEXTO_11 = {
    "titulo": "La receta de la abuela",
    "tipo": "literario",
    "nivel_mcer": "A2",
    "fuente": "",
    "orden": 11,
    "cuerpo": (
        "Cada domingo, Sofia iba a casa de su abuela a cocinar. A la abuela le encantaba "
        "hacer bizcochos y Sofia queria aprender. "
        "-Hoy te enseno mi receta secreta -dijo la abuela, sonriendo-. Pero tienes que "
        "escuchar con atencion. "
        "-Si, abuela -respondio Sofia, con los ojos brillantes. "
        "La abuela saco mucha harina, bastante azucar y un poco de sal. Nunca usaba "
        "levadura comprada: siempre preparaba la suya. "
        "-Primero batimos los huevos, luego anadimos el azucar y, por ultimo, la harina "
        "-explico la abuela-. Nunca lo hacemos todo a la vez. "
        "Sofia removio la mezcla con una cuchara de madera. La abuela la miraba con "
        "carino. "
        "-Abuela, ¿por que no usas la batidora electrica? -pregunto Sofia. "
        "-Porque con la cuchara se siente la textura -contesto la abuela-. Y la textura "
        "es lo mas importante. "
        "Sofia no dijo nada, pero entendio. Cuando el bizcocho estuvo en el horno, la "
        "abuela le conto que aquella receta era de su propia abuela, que la habia "
        "aprendido de nina en un pueblo pequeno. "
        "Al final, el bizcocho salio perfecto. Sofia se lo llevo a casa y lo compartio "
        "con sus padres. Nunca lo olvido: aquella tarde aprendio mas que una receta."
    ),
    "ejercicios": [
        {
            "tecnica_numero": 79,
            "enunciado": "En el texto, la abuela usa 'mucha harina', 'bastante azucar' y 'un poco de sal'. ¿Que indican estas palabras?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) El color de los ingredientes.",
                    "B) La cantidad de los ingredientes.",
                    "C) El sabor de los ingredientes.",
                ],
                "correcta": "B",
            },
            "orden": 1,
        },
        {
            "tecnica_numero": 80,
            "enunciado": "¿Que palabras del texto indican negacion?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) 'mucho' y 'bastante'.",
                    "B) 'nunca' y 'no'.",
                    "C) 'siempre' y 'tambien'.",
                ],
                "correcta": "B",
            },
            "orden": 2,
        },
        {
            "tecnica_numero": 85,
            "enunciado": "Cuando Sofia comparte el bizcocho con sus padres, ¿la accion es buena o mala?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Buena, porque comparte con otros lo que ha hecho.",
                    "B) Mala, porque se queda sin bizcocho.",
                    "C) Neutra, porque no afecta a nadie.",
                ],
                "correcta": "A",
            },
            "orden": 3,
        },
        {
            "tecnica_numero": 86,
            "enunciado": "¿Que oficio tiene la abuela, segun las herramientas que usa en el texto?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Medica, porque usa batas.",
                    "B) Cocinera o repostera, porque usa harina, horno, cuchara y batidora.",
                    "C) Jardinera, porque trabaja con plantas.",
                ],
                "correcta": "B",
            },
            "orden": 4,
        },
        {
            "tecnica_numero": 90,
            "enunciado": "En el dialogo '-Hoy te enseno mi receta secreta -dijo la abuela-', ¿quien habla?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Sofia.",
                    "B) La abuela.",
                    "C) El narrador.",
                ],
                "correcta": "B",
            },
            "orden": 5,
        },
        {
            "tecnica_numero": 91,
            "enunciado": "¿Que tipo de texto es 'La receta de la abuela'?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Un cuento, porque narra una historia con personajes.",
                    "B) Una noticia, porque informa de un hecho real.",
                    "C) Una receta, porque solo tiene ingredientes.",
                ],
                "correcta": "A",
            },
            "orden": 6,
        },
        {
            "tecnica_numero": 92,
            "enunciado": "¿Que anticipa el titulo 'La receta de la abuela'?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Que el texto tratara sobre una receta que la abuela ensena a Sofia.",
                    "B) Que el texto tratara sobre la vida de una abuela.",
                    "C) Que el texto tratara sobre un restaurante.",
                ],
                "correcta": "A",
            },
            "orden": 7,
        },
        {
            "tecnica_numero": 95,
            "enunciado": "En la oracion 'La abuela no usaba batidora porque con la cuchara se siente la textura', ¿cual es la causa y cual es la consecuencia?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Causa: no usa batidora. Consecuencia: se siente la textura con la cuchara.",
                    "B) Causa: se siente la textura con la cuchara. Consecuencia: no usa batidora.",
                    "C) No hay causa ni consecuencia en esa oracion.",
                ],
                "correcta": "B",
            },
            "orden": 8,
        },
        {
            "tecnica_numero": 96,
            "enunciado": "¿Cual de estas afirmaciones del texto es verdadera (segun el texto)?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) La abuela usaba levadura comprada.",
                    "B) La receta era de la propia abuela de la abuela, que la habia aprendido de nina.",
                    "C) Sofia no compartio el bizcocho con nadie.",
                ],
                "correcta": "B",
            },
            "orden": 9,
        },
    ],
}

# ═══════════════════════════════════════════════════════════════
# TEXTO 12 - B2, argumentativo: "El turismo masivo en las ciudades" (13 ejercicios)
# Cubre: 81, 82, 83, 84, 87, 88, 89, 93, 94, 97, 98, 99, 100
# ═══════════════════════════════════════════════════════════════
TEXTO_12 = {
    "titulo": "El turismo masivo en las ciudades",
    "tipo": "informativo",
    "nivel_mcer": "B2",
    "fuente": "Revista Ciudades Sostenibles, vol. 14, 2026",
    "orden": 12,
    "cuerpo": (
        "Cada verano, ciudades como Barcelona, Venecia o Lisboa reciben millones de "
        "turistas. Segun datos de la Organizacion Mundial del Turismo (OMT, 2025), el "
        "turismo internacional alcanzo los 1.500 millones de llegadas en 2024, una cifra "
        "record. Estos datos plantean una pregunta urgente: ¿puede una ciudad sostener un "
        "turismo ilimitado sin perder su identidad? "
        "El primer problema es la saturacion del espacio publico. Un estudio de la "
        "Universidad de Barcelona (2024) encontro que en el barrio Gotico la densidad de "
        "turistas en verano triplica la de residentes. Esta saturacion provoca un aumento "
        "del ruido, de los residuos y de los precios de la vivienda, y expulsa a los "
        "vecinos del centro. "
        "El segundo problema es la perdida de identidad cultural. Muchos expertos "
        "sostienen que el turismo masivo convierte los barrios historicos en parques "
        "tematicos: las tiendas tradicionales cierran y son sustituidas por tiendas de "
        "souvenirs; los restaurantes locales desaparecen y son reemplazados por franquicias "
        "internacionales. Un ejemplo de ello es el barrio de Alfama, en Lisboa, donde el "
        "numero de residentes ha caido un 30% en la ultima decada. "
        "Sin embargo, no todos estan de acuerdo. Algunos economistas sostienen que el "
        "turismo es una fuente esencial de ingresos y empleo para estas ciudades. "
        "Argumentan que, sin el turismo, muchos pequenos comercios quebrarian y aumentaria "
        "el desempleo juvenil. Como senala el economista Jose Maria Hernandez (2025) en su "
        "libro Ciudades en venta, 'el turismo no es el enemigo: el problema es como se "
        "gestiona'. "
        "En este debate, algunos politicos han recurrido a falacias. Un ejemplo claro es "
        "la frase del concejal de una ciudad mediterranea: 'Quien critique el turismo es "
        "un enemigo del progreso'. Este argumento es una falacia ad hominem: no refuta la "
        "critica, sino que ataca a quien la formula. "
        "El tercer problema es el impacto ambiental. El turismo masivo genera una huella "
        "de carbono significativa: los vuelos, los cruceros y el consumo de agua y energia "
        "de los hoteles contribuyen al cambio climatico. Un informe de la UNESCO (2024) "
        "senala que el turismo es responsable del 8% de las emisiones globales de CO2. "
        "¿Quien puede negar que el turismo masivo esta transformando nuestras ciudades? "
        "La respuesta no es dejar de viajar, sino regular el turismo para que sea "
        "sostenible. Como en la fabula de El perro del hortelano, que no come ni deja "
        "comer, el turismo descontrolado termina destruyendo aquello que lo hace posible: "
        "la ciudad misma. "
        "La solucion pasa por un modelo de turismo que combine el respeto al patrimonio, "
        "la proteccion de los vecinos y la sostenibilidad ambiental. No es una utopia: "
        "ciudades como Copenhague o Amsterdam ya han empezado a regular el alquiler "
        "turistico y a limitar la llegada de cruceros. El reto es encontrar un equilibrio "
        "entre los beneficios economicos y la calidad de vida de los residentes."
    ),
    "ejercicios": [
        {
            "tecnica_numero": 81,
            "enunciado": "¿Cual es la tesis del texto?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) El turismo masivo genera 1.500 millones de llegadas en 2024.",
                    "B) El turismo masivo transforma las ciudades y requiere regulacion para ser sostenible.",
                    "C) Barcelona es una ciudad con demasiados turistas.",
                ],
                "correcta": "B",
            },
            "orden": 1,
        },
        {
            "tecnica_numero": 82,
            "enunciado": "¿Cual es el contraargumento que aparece en el texto?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) El turismo es una fuente esencial de ingresos y empleo, y sin el muchos comercios quebrarian.",
                    "B) El turismo masivo satura el espacio publico.",
                    "C) El turismo genera una huella de carbono significativa.",
                ],
                "correcta": "A",
            },
            "orden": 2,
        },
        {
            "tecnica_numero": 83,
            "enunciado": "En el texto, 'Un estudio de la Universidad de Barcelona (2024) encontro que...' es una fuente primaria. ¿Cual de las siguientes seria una fuente secundaria?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) 'Un estudio de la Universidad de Barcelona (2024)'.",
                    "B) 'Un articulo de la revista Ciudades Sostenibles que resume el estudio de la Universidad de Barcelona'.",
                    "C) 'Una entrevista directa a un vecino del barrio Gotico'.",
                ],
                "correcta": "B",
            },
            "orden": 3,
        },
        {
            "tecnica_numero": 84,
            "enunciado": "La frase del concejal 'Quien critique el turismo es un enemigo del progreso' es una falacia. ¿Que tipo de falacia es?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Falacia ad hominem: ataca a la persona, no al argumento.",
                    "B) Generalizacion apresurada.",
                    "C) Apelacion a la autoridad.",
                ],
                "correcta": "A",
            },
            "orden": 4,
        },
        {
            "tecnica_numero": 87,
            "enunciado": "Segun el texto, ¿cual es una causa del impacto ambiental del turismo masivo?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Los vuelos, los cruceros y el consumo de agua y energia de los hoteles.",
                    "B) Que los turistas hablan idiomas distintos.",
                    "C) Que las ciudades son muy grandes.",
                ],
                "correcta": "A",
            },
            "orden": 5,
        },
        {
            "tecnica_numero": 88,
            "enunciado": "El autor menciona el barrio de Alfama (Lisboa) donde 'el numero de residentes ha caido un 30%'. ¿Que revela este ejemplo sobre su postura?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Una postura favorable al turismo masivo.",
                    "B) Una postura critica hacia los efectos del turismo masivo en los barrios historicos.",
                    "C) Una postura neutral: solo describe.",
                ],
                "correcta": "B",
            },
            "orden": 6,
        },
        {
            "tecnica_numero": 89,
            "enunciado": "¿Que contexto historico se puede inferir del texto?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Un contexto medieval, por las murallas y los caballeros.",
                    "B) Un contexto contemporaneo (siglo XXI), por los datos de la OMT (2024-2025), los vuelos y los cruceros.",
                    "C) Un contexto del siglo XIX, por las fabricas.",
                ],
                "correcta": "B",
            },
            "orden": 7,
        },
        {
            "tecnica_numero": 93,
            "enunciado": "¿Cual es el punto de vista del narrador del texto?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Narrador interno que participa en la historia y dice 'yo'.",
                    "B) Narrador externo en tercera persona con acceso a datos y al debate (punto de vista analitico).",
                    "C) Un dialogo entre dos personajes.",
                ],
                "correcta": "B",
            },
            "orden": 8,
        },
        {
            "tecnica_numero": 94,
            "enunciado": "El texto usa la 'etiqueta verde' como simbolo. ¿Que simboliza?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Simboliza la ecologia y el cuidado del medio ambiente.",
                    "B) Simboliza la hipocresia corporativa (greenwashing): una etiqueta que promete un mundo mejor pero no cambia las practicas.",
                    "C) Simboliza el color favorito de los turistas.",
                ],
                "correcta": "B",
            },
            "orden": 9,
        },
        {
            "tecnica_numero": 97,
            "enunciado": "¿Cual es el argumento principal del texto?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) El turismo masivo tiene efectos negativos (saturacion, perdida de identidad, impacto ambiental) que requieren regulacion.",
                    "B) Barcelona es la ciudad mas turistica del mundo.",
                    "C) Los turistas gastan mucho dinero.",
                ],
                "correcta": "A",
            },
            "orden": 10,
        },
        {
            "tecnica_numero": 98,
            "enunciado": "En el texto, 'Un estudio de la Universidad de Barcelona (2024)' es una fuente primaria. ¿Como se clasificaria una encuesta realizada por el propio autor del texto?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Fuente primaria: es una investigacion original.",
                    "B) Fuente secundaria: el autor solo resume otras fuentes.",
                    "C) No es una fuente, es una opinion.",
                ],
                "correcta": "A",
            },
            "orden": 11,
        },
        {
            "tecnica_numero": 99,
            "enunciado": "La frase del concejal 'Quien critique el turismo es un enemigo del progreso' es una falacia ad hominem. ¿Por que?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Porque ataca a la persona que critica (la llama 'enemigo') en lugar de refutar su argumento.",
                    "B) Porque generaliza a partir de pocos casos.",
                    "C) Porque apela a una autoridad.",
                ],
                "correcta": "A",
            },
            "orden": 12,
        },
        {
            "tecnica_numero": 100,
            "enunciado": "El texto cita al economista Hernandez: 'el turismo no es el enemigo: el problema es como se gestiona'. ¿Es una definicion solida?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Si: es clara, precisa, no circular, y delimita el problema (la gestion) sin repetir el termino.",
                    "B) No: es una definicion circular que repite el termino 'turismo'.",
                    "C) No: es demasiado larga para ser una definicion.",
                ],
                "correcta": "A",
            },
            "orden": 13,
        },
    ],
}

# ═══════════════════════════════════════════════════════════════
# MERGE CON JSON EXISTENTES + GUARDAR
# ═══════════════════════════════════════════════════════════════
JSON_TEC = Path("scripts/_lectura_tecnicas_demo.json")
JSON_TXT = Path("scripts/_lectura_textos_demo.json")

# ─── 1. Tecnicas ───
tecnicas = json.loads(JSON_TEC.read_text(encoding="utf-8")) if JSON_TEC.exists() else []
numeros_existentes = {t["numero"] for t in tecnicas}
nuevas_filtradas = [t for t in NUEVAS_TECNICAS if t["numero"] not in numeros_existentes]
tecnicas.extend(nuevas_filtradas)
JSON_TEC.write_text(json.dumps(tecnicas, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"[OK] Tecnicas: {len(nuevas_filtradas)} nuevas, total {len(tecnicas)}")

# ─── 2. Textos ───
textos = json.loads(JSON_TXT.read_text(encoding="utf-8")) if JSON_TXT.exists() else []
titulos_existentes = {t["titulo"] for t in textos}
textos_nuevos = [t for t in [TEXTO_11, TEXTO_12] if t["titulo"] not in titulos_existentes]
textos.extend(textos_nuevos)
JSON_TXT.write_text(json.dumps(textos, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"[OK] Textos: {len(textos_nuevos)} nuevos, total {len(textos)}")

# ─── 3. Distribucion final ───
from collections import Counter
print()
print("Distribucion por proceso:")
por_proceso = Counter(t["proceso"] for t in tecnicas)
for p in ["P1", "P2", "P3", "P4"]:
    print(f"  {p}: {por_proceso.get(p, 0)}")
print("Distribucion por nivel MCER:")
por_nivel = Counter(t["nivel_mcer"] for t in tecnicas)
for n in ["A1", "A2", "B1", "B2", "C1", "C2"]:
    print(f"  {n}: {por_nivel.get(n, 0)}")
print()
total_ej = sum(len(t.get("ejercicios", [])) for t in textos)
print(f"Total textos: {len(textos)}")
print(f"Total ejercicios: {total_ej}")
print(f"[OK] JSON tecnicas: {JSON_TEC} ({JSON_TEC.stat().st_size} bytes)")
print(f"[OK] JSON textos: {JSON_TXT} ({JSON_TXT.stat().st_size} bytes)")
