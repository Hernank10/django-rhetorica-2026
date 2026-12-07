"""
Fase 4 - Script 1: anade 20 tecnicas (59-78) y 2 textos (9, 10) a los JSON existentes.
Solo escribe JSON. NO ejecuta seeds.
"""
import json
from pathlib import Path

NUEVAS_TECNICAS = [
    # ─── P1 Localizacion (5 nuevas: 59-63) ───
    {
        "numero": 59, "proceso": "P1", "nivel_mcer": "A1",
        "titulo": "Localizar el objeto de una accion",
        "teoria": "El objeto de una accion es la persona, animal o cosa que recibe el efecto del verbo. Se distingue del sujeto (quien actua) y responde a la pregunta 'que?' o 'a quien?' despues del verbo.",
        "explicacion": "Identifica el verbo. Pregunta 'que?' o 'a quien?' para localizar el objeto. Ejemplo: 'Maria compro pan' -> que compro? Pan (objeto).",
        "regla": "El objeto responde a 'que?' o 'a quien?' despues del verbo.",
        "ejemplo_correcto": "En 'El nino pateo la pelota', el objeto es 'la pelota'.",
        "ejemplo_incorrecto": "Decir que el objeto es 'el nino'. El nino es el sujeto (quien actua).",
    },
    {
        "numero": 60, "proceso": "P1", "nivel_mcer": "A2",
        "titulo": "Localizar las palabras que indican orden (primero, luego)",
        "teoria": "En los textos narrativos e instructivos, el orden de las acciones se indica con marcadores: 'primero', 'luego', 'despues', 'finalmente', 'por ultimo'. Localizarlos ayuda a seguir la secuencia.",
        "explicacion": "Busca los marcadores de orden en el texto. Cada uno indica un paso o momento de la secuencia. Si el texto no los tiene, el orden se infiere del contenido.",
        "regla": "Los marcadores de orden (primero, luego, despues, finalmente) indican la secuencia de acciones.",
        "ejemplo_correcto": "En 'Primero lava las verduras, luego picalas', los marcadores 'primero' y 'luego' indican el orden.",
        "ejemplo_incorrecto": "Decir que el texto no tiene orden porque no hay numeros. Los marcadores temporales tambien indican orden.",
    },
    {
        "numero": 61, "proceso": "P1", "nivel_mcer": "B1",
        "titulo": "Localizar la conclusion de un texto argumentativo",
        "teoria": "En los textos argumentativos, la conclusion es la afirmacion que se deriva de los argumentos previos. Suele aparecer al final, marcada por conectores como 'por tanto', 'en conclusion', 'asi pues'.",
        "explicacion": "Lee el ultimo parrafo. Busca los conectores de conclusion. La oracion que los sigue es la conclusion. Si no hay conector, la conclusion se infiere de la sintesis final.",
        "regla": "La conclusion esta al final del texto y suele ir marcada por 'por tanto', 'en conclusion' o 'asi pues'.",
        "ejemplo_correcto": "En '...por tanto, podemos concluir que el reciclaje es rentable', la conclusion es la rentabilidad del reciclaje.",
        "ejemplo_incorrecto": "Decir que la conclusion es el primer argumento. La conclusion sintetiza los argumentos, no los introduce.",
    },
    {
        "numero": 62, "proceso": "P1", "nivel_mcer": "B2",
        "titulo": "Localizar la evidencia empirica en un texto academico",
        "teoria": "En los textos academicos, la evidencia empirica son los datos que sostienen las afirmaciones: estudios, encuestas, experimentos, estadisticas. Localizarla permite verificar la solidez del texto.",
        "explicacion": "Busca expresiones como 'un estudio de', 'segun datos de', 'el X% de', 'la encuesta revela'. Cada una introduce una evidencia empirica que puede verificarse.",
        "regla": "La evidencia empirica se reconoce por datos, estudios, encuestas o experimentos citados.",
        "ejemplo_correcto": "En 'Un estudio de la Universidad de Oxford (2024) encontro que...', la evidencia es el estudio citado.",
        "ejemplo_incorrecto": "Decir que 'la gente piensa que' es evidencia empirica. Una opinion general no es un dato verificable.",
    },
    {
        "numero": 63, "proceso": "P1", "nivel_mcer": "C1",
        "titulo": "Localizar la voz del autor en un texto con citas",
        "teoria": "En los textos academicos y periodisticos, la voz del autor se mezcla con las voces citadas (de otros autores, testigos o fuentes). Distinguirlas es esencial para saber que afirma el autor y que atribuye a otros.",
        "explicacion": "Busca las comillas, los verbos de habla ('afirma', 'sostiene', 'segun') y los nombres propios. Lo que va entre comillas es voz citada; lo que queda fuera es voz del autor.",
        "regla": "La voz del autor se distingue de las citas por las comillas, los verbos de habla y los nombres de las fuentes.",
        "ejemplo_correcto": "En 'Segun Garcia (2020), X. Sin embargo, considero que Y', 'X' es voz citada e 'Y' es voz del autor.",
        "ejemplo_incorrecto": "Atribuir al autor la frase que aparece entre comillas. Lo entrecomillado es de otro, no del autor del texto.",
    },
    # ─── P2 Inferencia (5 nuevas: 64-68) ───
    {
        "numero": 64, "proceso": "P2", "nivel_mcer": "A1",
        "titulo": "Inferir si una situacion es real o imaginaria",
        "teoria": "En los textos, las situaciones pueden ser reales (hechos verificables) o imaginarias (ficcion, fantasia). Distinguirlas es basico para entender el tipo de texto y su proposito.",
        "explicacion": "Preguntate: los hechos podrian ocurrir en la realidad? Hay elementos fantasticos (dragones, magia, animales que hablan)? Si los hay, la situacion es imaginaria.",
        "regla": "Una situacion es imaginaria si incluye elementos fantasticos o imposibles en la realidad.",
        "ejemplo_correcto": "En 'El dragon volo sobre el castillo', la situacion es imaginaria: los dragones no existen.",
        "ejemplo_incorrecto": "Decir que es real porque el castillo existe. El elemento fantastico (el dragon que vuela) hace que toda la escena sea imaginaria.",
    },
    {
        "numero": 65, "proceso": "P2", "nivel_mcer": "A2",
        "titulo": "Inferir el significado de un gesto o una mirada",
        "teoria": "En los textos narrativos, los gestos y las miradas comunican emociones o intenciones sin palabras. Inferir su significado permite comprender mejor a los personajes.",
        "explicacion": "Observa el gesto o la mirada en su contexto. Preguntate que emocion o intencion lo motiva: guino=complicidad, ceño fruncido=enojo o concentracion, mirada baja=tristeza o timidez.",
        "regla": "El significado del gesto o la mirada se infiere de la emocion o intencion que lo motiva en el contexto.",
        "ejemplo_correcto": "En 'Le guino un ojo a su hermano', el guino sugiere complicidad.",
        "ejemplo_incorrecto": "Decir que el guino es un tic nervioso. El contexto de 'a su hermano' sugiere complicidad, no un tic.",
    },
    {
        "numero": 66, "proceso": "P2", "nivel_mcer": "B1",
        "titulo": "Inferir la causa de un problema social en un texto",
        "teoria": "En los textos informativos y de opinion, los problemas sociales (pobreza, desempleo, contaminacion) tienen causas que no siempre se declaran: se infieren de los datos y del contexto.",
        "explicacion": "Identifica el problema. Preguntate: que factores podrian explicarlo? Que datos del texto apuntan a una causa? La causa se infiere de la relacion entre problema y contexto.",
        "regla": "La causa de un problema social se infiere de los datos y del contexto del texto.",
        "ejemplo_correcto": "En un texto que dice 'el desempleo juvenil crecio al 25% tras la crisis', se infiere que la crisis es una causa del desempleo.",
        "ejemplo_incorrecto": "Decir que no hay causa porque no se dice explicitamente. Los datos del texto permiten inferirla.",
    },
    {
        "numero": 67, "proceso": "P2", "nivel_mcer": "B2",
        "titulo": "Inferir la intencion de una pregunta retorica",
        "teoria": "Una pregunta retorica no espera respuesta: afirma algo de forma enfatica. Inferir su intencion (criticar, persuadir, ironizar) es esencial para comprender textos argumentativos.",
        "explicacion": "Preguntate: la pregunta espera respuesta o ya la sugiere? La intencion se infiere del contexto. 'Quien puede negar que...?' afirma que algo es evidente.",
        "regla": "La pregunta retorica no espera respuesta: su intencion se infiere del contexto argumentativo.",
        "ejemplo_correcto": "En 'Quien puede negar que el reciclaje es necesario?', la pregunta afirma que el reciclaje es necesario.",
        "ejemplo_incorrecto": "Responder 'si' o 'no' a la pregunta. Las preguntas retoricas no esperan respuesta.",
    },
    {
        "numero": 68, "proceso": "P2", "nivel_mcer": "C1",
        "titulo": "Inferir el publico objetivo de un texto",
        "teoria": "Todo texto tiene un publico objetivo (ninos, jovenes, profesionales, expertos, publico general). Inferirlo permite comprender las elecciones del autor (vocabulario, tono, ejemplos).",
        "explicacion": "Observa el vocabulario (tecnico o coloquial), los ejemplos (cotidianos o especializados), el tono (formal o cercano). Esas pistas revelan a quien va dirigido el texto.",
        "regla": "El publico objetivo se infiere del vocabulario, los ejemplos y el tono del texto.",
        "ejemplo_correcto": "En un texto con vocabulario tecnico y citas academicas, el publico es especializado.",
        "ejemplo_incorrecto": "Decir que el publico es 'todo el mundo'. Ningun texto se dirige a todos por igual.",
    },
    # ─── P3 Interpretacion (5 nuevas: 69-73) ───
    {
        "numero": 69, "proceso": "P3", "nivel_mcer": "A1",
        "titulo": "Reconocer el orden de los hechos en una narracion",
        "teoria": "En los textos narrativos, los hechos ocurren en un orden (inicio, desarrollo, desenlace). Reconocerlo ayuda a entender la historia como una secuencia.",
        "explicacion": "Lee la historia completa. Preguntate: que ocurre primero? Que despues? Que al final? El orden puede estar marcado por tiempos verbales o por conectores.",
        "regla": "El orden de los hechos se reconoce por los tiempos verbales y los conectores temporales.",
        "ejemplo_correcto": "En 'Primero llego, luego comio y finalmente se fue', el orden es claro por los marcadores.",
        "ejemplo_incorrecto": "Decir que todos los hechos ocurren a la vez. Toda narracion tiene un orden temporal.",
    },
    {
        "numero": 70, "proceso": "P3", "nivel_mcer": "A2",
        "titulo": "Identificar el escenario de una historia",
        "teoria": "El escenario es el lugar donde ocurre la historia. Incluye no solo el espacio fisico (ciudad, bosque, casa) sino tambien la atmosfera (alegre, tetrica, cotidiana).",
        "explicacion": "Busca las expresiones de lugar y las descripciones del ambiente. Preguntate: donde estan los personajes? Como es ese lugar? El escenario se construye con esos detalles.",
        "regla": "El escenario se identifica por las expresiones de lugar y las descripciones del ambiente.",
        "ejemplo_correcto": "En 'En un bosque oscuro y silencioso, el lobo acechaba', el escenario es el bosque oscuro.",
        "ejemplo_incorrecto": "Decir que el escenario es 'el lobo'. El lobo es un personaje, no el lugar.",
    },
    {
        "numero": 71, "proceso": "P3", "nivel_mcer": "B1",
        "titulo": "Reconocer la moraleja de una fabula",
        "teoria": "La moraleja es la ensenanza que se extrae de una fabula o cuento. Suele estar al final, explicita o implicita, y se expresa como una maxima o consejo.",
        "explicacion": "Lee el final de la historia. Preguntate: que ensenanza deja? Si no esta explicita, se infiere del comportamiento de los personajes y sus consecuencias.",
        "regla": "La moraleja es la ensenanza que se extrae de la historia, a menudo al final.",
        "ejemplo_correcto": "En la fabula de la liebre y la tortuga, la moraleja es 'la perseverancia vence al talento'.",
        "ejemplo_incorrecto": "Decir que la moraleja es el argumento de la historia. La moraleja es la ensenanza, no el relato.",
    },
    {
        "numero": 72, "proceso": "P3", "nivel_mcer": "B2",
        "titulo": "Interpretar el simbolismo de un objeto en un cuento",
        "teoria": "En los cuentos, ciertos objetos pueden tener un significado simbolico: un reloj puede representar el paso del tiempo, una puerta la oportunidad, un espejo la identidad.",
        "explicacion": "Identifica el objeto y observa como aparece en la historia. Preguntate: que representa para los personajes? Que emocion o idea evoca? El simbolismo se construye por repeticion y por el contexto.",
        "regla": "El simbolismo del objeto se construye por su aparicion repetida y por el contexto de la historia.",
        "ejemplo_correcto": "En un cuento donde un reloj se detiene al morir el abuelo, el reloj simboliza el tiempo y la muerte.",
        "ejemplo_incorrecto": "Decir que el reloj solo sirve para ver la hora. En un cuento, los objetos significan mas alla de su funcion literal.",
    },
    {
        "numero": 73, "proceso": "P3", "nivel_mcer": "C2",
        "titulo": "Interpretar la ambiguedad deliberada de un texto literario",
        "teoria": "Algunos textos literarios dejan deliberadamente varios sentidos posibles (un final abierto, un personaje ambiguo, una metafora polisemica). Interpretar esa ambiguedad es parte de la lectura literaria avanzada.",
        "explicacion": "Identifica el pasaje ambiguo. Preguntate: cuantas interpretaciones razonables permite? Cual es la mas coherente con el conjunto? La ambiguedad no es un defecto: es un recurso.",
        "regla": "La ambiguedad literaria permite varias interpretaciones igualmente validas; el lector elige la mas coherente.",
        "ejemplo_correcto": "En un cuento que termina con 'Y entonces desperto', el final puede ser real (desperto de un sueño) o metaforico (desperto a la realidad).",
        "ejemplo_incorrecto": "Decir que el final es 'malo' porque no se entiende. La ambiguedad es intencional, no un error.",
    },
    # ─── P4 Analisis (5 nuevas: 74-78) ───
    {
        "numero": 74, "proceso": "P4", "nivel_mcer": "A2",
        "titulo": "Distinguir hechos de fantasia en un texto",
        "teoria": "En los textos, los hechos (verificables, posibles) se distinguen de la fantasia (imposible, inventada). Distinguirlos es basico para saber que tipo de texto se lee.",
        "explicacion": "Preguntate: esto podria ocurrir en la realidad? Hay elementos imposibles (animales que hablan, magia)? Si los hay, es fantasia; si no, es un hecho.",
        "regla": "Un hecho es posible o verificable; la fantasia incluye elementos imposibles o inventados.",
        "ejemplo_correcto": "En 'El caballo volo sobre la ciudad', 'el caballo volo' es fantasia: los caballos no vuelan.",
        "ejemplo_incorrecto": "Decir que todo el texto es fantasia porque hay un caballo. El caballo existe; lo fantastico es que vuele.",
    },
    {
        "numero": 75, "proceso": "P4", "nivel_mcer": "B1",
        "titulo": "Identificar el proposito de un parrafo introductorio",
        "teoria": "El parrafo introductorio de un texto cumple una funcion: presentar el tema, contextualizar, plantear una pregunta o enganchar al lector. Identificar su proposito ayuda a comprender la estructura del texto.",
        "explicacion": "Lee el primer parrafo. Preguntate: que busca? Presentar el tema? Dar contexto? Sorprender al lector? El proposito se reconoce por las estrategias usadas (pregunta, anecdota, dato impactante).",
        "regla": "El proposito del parrafo introductorio se reconoce por las estrategias usadas (presentar, contextualizar, preguntar).",
        "ejemplo_correcto": "En un texto que empieza 'Sabias que el 67% de los adultos usa redes a diario?', el proposito es enganchar con un dato.",
        "ejemplo_incorrecto": "Decir que el parrafo introductorio 'no hace nada'. Siempre tiene una funcion en el texto.",
    },
    {
        "numero": 76, "proceso": "P4", "nivel_mcer": "B2",
        "titulo": "Evaluar la relevancia de un ejemplo en un argumento",
        "teoria": "En los textos argumentativos, los ejemplos ilustran los argumentos. Evaluar su relevancia permite juzgar si el ejemplo realmente apoya el argumento o si es un caso aislado.",
        "explicacion": "Identifica el argumento y el ejemplo. Preguntate: el ejemplo es representativo? Se relaciona directamente con la tesis? Un ejemplo relevante refuerza el argumento; uno irrelevante lo debilita.",
        "regla": "Un ejemplo es relevante si es representativo y se relaciona directamente con el argumento.",
        "ejemplo_correcto": "Argumento: 'el ejercicio es bueno para la salud'. Ejemplo: 'correr 30 minutos reduce el riesgo cardiaco'. Ejemplo relevante.",
        "ejemplo_incorrecto": "Argumento: 'el ejercicio es bueno para la salud'. Ejemplo: 'mi vecino corre y es feliz'. Ejemplo irrelevante.",
    },
    {
        "numero": 77, "proceso": "P4", "nivel_mcer": "C1",
        "titulo": "Detectar el sesgo de seleccion en una muestra",
        "teoria": "En los textos con datos, el sesgo de seleccion ocurre cuando la muestra no es representativa del grupo que se quiere estudiar. Detectar este sesgo es esencial para evaluar la validez de las conclusiones.",
        "explicacion": "Preguntate: quien fue encuestado? La muestra es representativa? Hay grupos sistematicamente excluidos? Un sesgo de seleccion invalida las conclusiones generales.",
        "regla": "Hay sesgo de seleccion si la muestra no es representativa del grupo estudiado.",
        "ejemplo_correcto": "Una encuesta sobre el uso de internet hecha solo en una universidad no representa a toda la poblacion: hay sesgo de seleccion.",
        "ejemplo_incorrecto": "Aceptar la conclusion general sin preguntar quien fue encuestado. La representatividad de la muestra es clave.",
    },
    {
        "numero": 78, "proceso": "P4", "nivel_mcer": "C2",
        "titulo": "Evaluar la solidez de una conclusion estadistica",
        "teoria": "En los textos academicos y periodisticos, las conclusiones basadas en datos pueden ser solidas o debiles. Evaluar su solidez requiere atender a la muestra, la significacion estadistica y la interpretacion.",
        "explicacion": "Preguntate: la muestra es suficiente? La diferencia observada es estadisticamente significativa? La interpretacion de los datos es correcta? Una conclusion estadistica solida se apoya en evidencia robusta.",
        "regla": "Una conclusion estadistica es solida si la muestra es suficiente, la diferencia es significativa y la interpretacion es correcta.",
        "ejemplo_correcto": "Un estudio con 10.000 participantes y significacion estadistica alta permite una conclusion solida.",
        "ejemplo_incorrecto": "Concluir que 'el cafe cura el cancer' a partir de un estudio con 20 personas. La muestra es insuficiente.",
    },
]
# ═══════════════════════════════════════════════════════════════
# TEXTO 9 - A2, literario: "El gato que hablaba" (10 ejercicios)
# Cubre: 59, 60, 64, 65, 69, 70, 74
# ═══════════════════════════════════════════════════════════════
TEXTO_9 = {
    "titulo": "El gato que hablaba",
    "tipo": "literario",
    "nivel_mcer": "A2",
    "fuente": "",
    "orden": 9,
    "cuerpo": (
        "Una manana de primavera, Pablo encontro un gato gris sentado en el muro de su "
        "jardin. El gato lo miro fijamente y dijo: "
        "-Buenos dias, Pablo. "
        "Pablo se quedo paralizado. Los gatos no hablan. Pero aquel gato acababa de decir "
        "su nombre. "
        "-No tengas miedo -dijo el gato-. Solo quiero compania. "
        "Pablo, despues de dudar un momento, se sento en el muro junto al gato. El gato le "
        "conto que vivia en el tejado de la casa vecina y que pasaba los dias mirando a la "
        "gente. "
        "-Primero observo, luego decido si me acerco -explico el gato. "
        "Durante toda la tarde, Pablo y el gato hablaron de todo: de los pajaros, de las "
        "nubes, de los ruidos de la calle. Al anochecer, el gato se estiro, bostezo y dijo: "
        "-Me voy. Manana volvere. "
        "Y salto del muro con elegancia. Pablo lo miro alejarse por el tejado. Al dia "
        "siguiente, cuando bajo al jardin, el gato gris ya estaba alli, esperandolo, con "
        "los ojos brillantes y la cola levantada."
    ),
    "ejercicios": [
        {
            "tecnica_numero": 64,
            "enunciado": "¿La situacion del texto es real o imaginaria?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Real, porque hay un jardin y un gato.",
                    "B) Imaginaria, porque el gato habla y los gatos no hablan en la realidad.",
                    "C) Real, porque Pablo es un nino real.",
                ],
                "correcta": "B",
            },
            "orden": 1,
        },
        {
            "tecnica_numero": 74,
            "enunciado": "¿Que elemento del texto es fantastico?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Que el gato este sentado en el muro.",
                    "B) Que el gato hable y diga el nombre de Pablo.",
                    "C) Que el gato duerma en un tejado.",
                ],
                "correcta": "B",
            },
            "orden": 2,
        },
        {
            "tecnica_numero": 59,
            "enunciado": "En la oracion 'Pablo encontro un gato gris', ¿cual es el objeto?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Pablo.",
                    "B) Un gato gris.",
                    "C) Una manana de primavera.",
                ],
                "correcta": "B",
            },
            "orden": 3,
        },
        {
            "tecnica_numero": 59,
            "enunciado": "En 'El gato salto del muro', ¿cual es el objeto?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) El gato.",
                    "B) Del muro (complemento de lugar, no objeto directo).",
                    "C) No hay objeto directo: 'saltar' es intransitivo.",
                ],
                "correcta": "C",
            },
            "orden": 4,
        },
        {
            "tecnica_numero": 65,
            "enunciado": "¿Que sugiere que el gato 'lo miro fijamente'?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Que el gato tiene un problema en los ojos.",
                    "B) Que el gato quiere llamar la atencion de Pablo con intencion.",
                    "C) Que el gato no ve bien.",
                ],
                "correcta": "B",
            },
            "orden": 5,
        },
        {
            "tecnica_numero": 65,
            "enunciado": "¿Que sugiere que el gato este 'con los ojos brillantes y la cola levantada'?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Que el gato esta enojado y va a atacar.",
                    "B) Que el gato esta contento y espera a Pablo.",
                    "C) Que el gato tiene frio.",
                ],
                "correcta": "B",
            },
            "orden": 6,
        },
        {
            "tecnica_numero": 70,
            "enunciado": "¿Cual es el escenario principal del texto?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Una playa en verano.",
                    "B) El jardin de Pablo y el muro, con el tejado de la casa vecina.",
                    "C) Una escuela.",
                ],
                "correcta": "B",
            },
            "orden": 7,
        },
        {
            "tecnica_numero": 69,
            "enunciado": "¿Que ocurre primero en la historia?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Pablo se sienta en el muro junto al gato.",
                    "B) Pablo encuentra un gato gris en el muro de su jardin.",
                    "C) El gato se va saltando del muro.",
                ],
                "correcta": "B",
            },
            "orden": 8,
        },
        {
            "tecnica_numero": 60,
            "enunciado": "En la frase 'Primero observo, luego decido si me acerco', ¿que palabras indican orden?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) 'observo' y 'decido'.",
                    "B) 'Primero' y 'luego'.",
                    "C) 'me' y 'si'.",
                ],
                "correcta": "B",
            },
            "orden": 9,
        },
        {
            "tecnica_numero": 74,
            "enunciado": "¿Cual de estas frases del texto es un hecho real (no fantastico)?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) 'El gato lo miro fijamente y dijo: Buenos dias, Pablo'.",
                    "B) 'Pablo se sento en el muro junto al gato'.",
                    "C) 'El gato le conto que vivia en el tejado'.",
                ],
                "correcta": "B",
            },
            "orden": 10,
        },
    ],
}

# ═══════════════════════════════════════════════════════════════
# TEXTO 10 - B2, argumentativo: "La moda rapida y el costo humano" (13 ejercicios)
# Cubre: 61, 62, 63, 66, 67, 68, 71, 72, 73, 75, 76, 77, 78
# ═══════════════════════════════════════════════════════════════
TEXTO_10 = {
    "titulo": "La moda rapida y el costo humano",
    "tipo": "informativo",
    "nivel_mcer": "B2",
    "fuente": "Revista de Consumo Consciente, vol. 5, 2026",
    "orden": 10,
    "cuerpo": (
        "La industria de la moda rapida (fast fashion) ha transformado la manera en que "
        "consumimos ropa. Segun el informe Textile Exchange 2025, la produccion global de "
        "prendas se ha duplicado en los ultimos veinte anos, mientras que el tiempo medio "
        "de uso de una prenda se ha reducido a la mitad. Estos datos deberian hacernos "
        "reflexionar: compramos mas ropa que nunca y la usamos menos tiempo que nunca. "
        "El primer problema es el costo humano. Segun la Organizacion Internacional del "
        "Trabajo (OIT, 2024), mas de 40 millones de personas trabajan en la industria "
        "textil en condiciones precarias: jornadas de 12 horas, salarios por debajo del "
        "minimo y exposicion a productos quimicos toxicos. Un estudio de la Universidad de "
        "Lund (2023) realizado en dos distritos de Bangladesh encontro que el 78% de las "
        "trabajadoras textiles no tiene contrato formal. No es casualidad que las prendas "
        "mas baratas se produzcan en los paises con menos regulacion laboral. "
        "El segundo problema es el impacto ambiental. La produccion textil consume mas "
        "agua que cualquier otra industria despues de la agricultura. Un solo par de "
        "vaqueros requiere unos 7.500 litros de agua, segun la UNESCO (2023). Ademas, la "
        "moda rapida genera 92 millones de toneladas de residuos textiles al ano, y solo "
        "el 12% se recicla. El vaquero, ese objeto cotidiano que usamos sin pensar, se "
        "convierte asi en un simbolo del costo ambiental de nuestra ropa. "
        "El tercer problema es el greenwashing. Muchas marcas se presentan como "
        "'sostenibles' o 'eco-friendly' sin cambiar sus practicas. Como senala la "
        "periodista Elizabeth Cline (2021) en su libro The Conscious Closet, 'la moda "
        "sostenible no es una etiqueta: es una cadena de produccion completamente "
        "distinta'. Etiquetar una camiseta como 'verde' mientras se produce en talleres "
        "sin condiciones laborales no es sostenibilidad: es marketing. La etiqueta verde, "
        "ese pequeno rectangulo que promete un mundo mejor, se convierte en un simbolo de "
        "la hipocresia corporativa. "
        "¿Quien puede negar que la moda rapida tiene un costo humano y ambiental que no "
        "podemos seguir ignorando? Como en la fabula de La cigarra y la hormiga, el que "
        "solo piensa en el placer inmediato y no en el futuro termina pagando las "
        "consecuencias. Y 'pagar las consecuencias' puede significar muchas cosas: pagar "
        "mas dinero, pagar con la salud, o pagar con el planeta. "
        "Un dato para la reflexion: segun un informe de McKinsey (2024), el 67% de los "
        "consumidores dice estar dispuesto a pagar mas por ropa sostenible. Sin embargo, "
        "solo el 23% lo hace realmente. ¿Por que esta diferencia? La respuesta es compleja "
        "y admite varias lecturas. "
        "La solucion no es dejar de comprar ropa, sino comprar menos y mejor. Un "
        "consumidor informado puede exigir transparencia a las marcas y preferir prendas "
        "duraderas, producidas en condiciones justas. La moda sostenible es posible, pero "
        "requiere un cambio de mentalidad: del consumo rapido al consumo consciente."
    ),
    "ejercicios": [
        {
            "tecnica_numero": 75,
            "enunciado": "¿Cual es el proposito del parrafo introductorio del texto?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Dar la solucion al problema de la moda rapida.",
                    "B) Presentar el fenomeno de la moda rapida con datos impactantes para enganchar al lector.",
                    "C) Despedirse del lector.",
                ],
                "correcta": "B",
            },
            "orden": 1,
        },
        {
            "tecnica_numero": 62,
            "enunciado": "¿Cual de estas afirmaciones del texto es evidencia empirica?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) 'La moda rapida es mala'.",
                    "B) 'Segun la OIT (2024), mas de 40 millones de personas trabajan en la industria textil en condiciones precarias'.",
                    "C) 'Deberiamos comprar menos ropa'.",
                ],
                "correcta": "B",
            },
            "orden": 2,
        },
        {
            "tecnica_numero": 63,
            "enunciado": "En la frase 'Como senala la periodista Elizabeth Cline (2021)... la moda sostenible no es una etiqueta...', ¿que parte es voz citada y cual es voz del autor?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Todo es voz del autor.",
                    "B) La cita de Cline es voz citada; el resto del texto es voz del autor.",
                    "C) Todo es voz citada.",
                ],
                "correcta": "B",
            },
            "orden": 3,
        },
        {
            "tecnica_numero": 66,
            "enunciado": "Segun el texto, ¿cual es una causa de las condiciones laborales precarias en la industria textil?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) La falta de regulacion laboral en los paises donde se produce.",
                    "B) Que los trabajadores no quieren contratos.",
                    "C) Que la ropa es muy cara.",
                ],
                "correcta": "A",
            },
            "orden": 4,
        },
        {
            "tecnica_numero": 67,
            "enunciado": "La pregunta '¿Quien puede negar que la moda rapida tiene un costo humano y ambiental que no podemos seguir ignorando?' es retorica. ¿Que intencion tiene?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Pedir una respuesta concreta al lector.",
                    "B) Afirmar de forma enfatica que la moda rapida tiene un costo que no se puede ignorar.",
                    "C) Expresar una duda del autor.",
                ],
                "correcta": "B",
            },
            "orden": 5,
        },
        {
            "tecnica_numero": 68,
            "enunciado": "¿A que publico objetivo parece dirigido el texto?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) A ninos de primaria, por el vocabulario sencillo.",
                    "B) A consumidores informados o interesados en sostenibilidad, por los datos y el tono reflexivo.",
                    "C) A especialistas en quimica textil, por los terminos tecnicos.",
                ],
                "correcta": "B",
            },
            "orden": 6,
        },
        {
            "tecnica_numero": 71,
            "enunciado": "El texto cita la fabula de 'La cigarra y la hormiga'. ¿Cual es la moraleja que el autor usa para apoyar su argumento?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Que hay que trabajar sin descanso.",
                    "B) Que el que solo piensa en el placer inmediato y no en el futuro termina pagando las consecuencias.",
                    "C) Que las hormigas son mas inteligentes que las cigarras.",
                ],
                "correcta": "B",
            },
            "orden": 7,
        },
        {
            "tecnica_numero": 61,
            "enunciado": "¿Cual es la conclusion del texto?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) La moda rapida es inevitable y no se puede cambiar.",
                    "B) La solucion no es dejar de comprar ropa, sino comprar menos y mejor, exigiendo transparencia a las marcas.",
                    "C) Los consumidores deben dejar de comprar ropa para siempre.",
                ],
                "correcta": "B",
            },
            "orden": 8,
        },
        {
            "tecnica_numero": 72,
            "enunciado": "El 'vaquero' y la 'etiqueta verde' aparecen en el texto con un valor simbolico. ¿Que simbolizan?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) El vaquero simboliza la moda juvenil; la etiqueta verde, la ecologia.",
                    "B) El vaquero simboliza el costo ambiental de nuestra ropa; la etiqueta verde, la hipocresia corporativa (greenwashing).",
                    "C) El vaquero y la etiqueta verde no tienen valor simbolico.",
                ],
                "correcta": "B",
            },
            "orden": 9,
        },
        {
            "tecnica_numero": 73,
            "enunciado": "La frase 'pagar las consecuencias puede significar muchas cosas: pagar mas dinero, pagar con la salud, o pagar con el planeta' es deliberadamente ambigua. ¿Cual es la interpretacion mas coherente con el texto?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Solo significa pagar mas dinero por la ropa.",
                    "B) La ambiguedad es intencional: el autor senala que las consecuencias de la moda rapida son multiples (economicas, sanitarias, ambientales).",
                    "C) Es un error del autor que no se entiende.",
                ],
                "correcta": "B",
            },
            "orden": 10,
        },
        {
            "tecnica_numero": 76,
            "enunciado": "El texto menciona la fabula de 'La cigarra y la hormiga' como ejemplo para apoyar su argumento. ¿Es un ejemplo relevante?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Si, porque ilustra la idea de que el placer inmediato sin previsión tiene consecuencias.",
                    "B) No, porque las fabulas no tienen relacion con la moda.",
                    "C) No, porque es un ejemplo demasiado infantil.",
                ],
                "correcta": "A",
            },
            "orden": 11,
        },
        {
            "tecnica_numero": 77,
            "enunciado": "El texto cita un informe de McKinsey (2024) segun el cual el 67% de los consumidores dice estar dispuesto a pagar mas por ropa sostenible, pero solo el 23% lo hace. ¿Hay sesgo de seleccion en esta muestra?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) No se puede saber: el texto no especifica quien fue encuestado ni como se selecciono la muestra.",
                    "B) No, porque McKinsey es una consultora de prestigio.",
                    "C) Si, porque el 67% es un porcentaje muy alto.",
                ],
                "correcta": "A",
            },
            "orden": 12,
        },
        {
            "tecnica_numero": 78,
            "enunciado": "El texto dice que la produccion textil 'genera 92 millones de toneladas de residuos al ano, y solo el 12% se recicla' (UNESCO, 2023). ¿Que hace que esta conclusion sea solida?",
            "tipo": "multiple_choice",
            "payload": {
                "opciones": [
                    "A) Que la cita un organismo internacional (UNESCO) y presenta datos concretos y verificables.",
                    "B) Que el autor lo afirma sin citar fuente.",
                    "C) Que es una opinion personal del autor.",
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
textos_nuevos = [t for t in [TEXTO_9, TEXTO_10] if t["titulo"] not in titulos_existentes]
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
