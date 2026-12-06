# scripts/_gen_gramatica_a1.py
# Extiende Curso id=25 "Curso 01 - Principiante" con un bloque de GRAMÁTICA CASTELLANA A1.
# Añade: 5 módulos (orden 4-8), 17 lecciones, 17 técnicas (901-917), 34 ejercicios, 1 evaluación final (10 preguntas).
# Idempotente (get_or_create). Dry-run por defecto; --apply para escribir.
# Uso:
#   python scripts\_gen_gramatica_a1.py            # dry-run
#   python scripts\_gen_gramatica_a1.py --apply    # aplica

import os, sys, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")

import django
django.setup()

from django.apps import apps
from django.db import transaction

Curso              = apps.get_model("core", "Curso")
Modulo             = apps.get_model("core", "Modulo")
Leccion            = apps.get_model("core", "Leccion")
TecnicaGramatical  = apps.get_model("core", "TecnicaGramatical")
EjercicioGramatical= apps.get_model("core", "EjercicioGramatical")
EvaluacionCurso    = apps.get_model("core", "EvaluacionCurso")
PreguntaEvaluacion = apps.get_model("core", "PreguntaEvaluacion")

CURSO_ID   = 25
NUMERO_BASE = 901
EVAL_TITULO = "Evaluación final — Gramática Castellana A1"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def ej(enunciado, opciones, regla):
    """Construye payload tipo=1 a partir de [(texto, correcta, razon), ...]."""
    return {
        "enunciado": enunciado,
        "opciones": [
            {"id": chr(97 + i), "texto": t, "correcta": bool(c), "razon": r}
            for i, (t, c, r) in enumerate(opciones)
        ],
        "justificacion_obligatoria": True,
        "regla": regla,
    }


# ---------------------------------------------------------------------------
# CONTENIDO: módulos → lecciones → técnica → ejercicios
# ---------------------------------------------------------------------------

MODULOS = [
    # ============ MÓDULO 4: El sustantivo y el artículo (bloque C) ============
    {
        "titulo": "Gramática A1 · El sustantivo y el artículo",
        "descripcion": "Género y número del sustantivo; artículos definidos e indefinidos.",
        "orden": 4, "bloque": "C",
        "lecciones": [
            {
                "titulo": "El género del sustantivo",
                "contenido": (
                    "En castellano los sustantivos tienen género gramatical: masculino o femenino "
                    "(no hay neutro). La mayoría de los que terminan en -o son masculinos (niño, libro) "
                    "y los que terminan en -a son femeninos (niña, mesa). Hay excepciones: 'día', 'mapa' "
                    "y 'problema' son masculinos; 'mano' y 'noche' son femeninos."
                ),
                "tipo": "teoria", "duracion": 20,
                "tecnica": {
                    "titulo": "El género del sustantivo",
                    "teoria": "Los sustantivos en castellano son masculinos o femeninos. No existe el género neutro.",
                    "explicacion": ("La terminación suele dar pistas: -o → masculino, -a → femenino. "
                                    "Pero hay excepciones frecuentes que conviene memorizar: día, mapa, "
                                    "problema, planeta, idioma (masculinos); mano, noche, flor, sartén (femeninos)."),
                    "regla": "-o → masculino; -a → femenino (con excepciones).",
                    "ejemplo_correcto": "El niño, la niña, el libro, la mesa.",
                    "ejemplo_incorrecto": "La niño, el mesa.",
                },
                "ejercicios": [
                    ej("El sustantivo 'niño' es…",
                       [("Masculino singular.", True, "Termina en -o y designa a un varón."),
                        ("Femenino singular.", False, "El artículo 'el' y la terminación -o indican masculino."),
                        ("Masculino plural.", False, "Sería 'niños'.")],
                       "Sustantivos en -o suelen ser masculinos."),
                    ej("El sustantivo 'mesa' es…",
                       [("Masculino singular.", False, "Termina en -a."),
                        ("Femenino singular.", True, "Termina en -a y lleva artículo 'la'."),
                        ("Femenino plural.", False, "Sería 'mesas'.")],
                       "Sustantivos en -a suelen ser femeninos."),
                ],
            },
            {
                "titulo": "El número del sustantivo",
                "contenido": (
                    "Los sustantivos pueden estar en singular (uno) o en plural (más de uno). "
                    "El plural se forma añadiendo -s si termina en vocal (libro → libros) y -es "
                    "si termina en consonante (árbol → árboles)."
                ),
                "tipo": "teoria", "duracion": 20,
                "tecnica": {
                    "titulo": "El número del sustantivo",
                    "teoria": "El sustantivo tiene número: singular (uno) o plural (varios).",
                    "explicacion": "Plural: + -s si termina en vocal; + -es si termina en consonante.",
                    "regla": "Vocal → +s; consonante → +es.",
                    "ejemplo_correcto": "Libro → libros; árbol → árboles; luz → luces.",
                    "ejemplo_incorrecto": "Libroes, árbols.",
                },
                "ejercicios": [
                    ej("El plural de 'libro' es…",
                       [("Libros.", True, "Termina en vocal y se añade -s."),
                        ("Libroes.", False, "No se añade -es tras vocal."),
                        ("Libros y libroes.", False, "Solo 'libros' es correcto.")],
                       "Vocal final → +s."),
                    ej("El plural de 'árbol' es…",
                       [("Árbols.", False, "No se añade -s tras consonante."),
                        ("Árboles.", True, "Termina en consonante y se añade -es."),
                        ("Árbolos.", False, "No se añade -os.")],
                       "Consonante final → +es."),
                ],
            },
            {
                "titulo": "El artículo definido",
                "contenido": (
                    "Los artículos definidos son: el, la, los, las. Concuerdan en género y número "
                    "con el sustantivo al que acompañan."
                ),
                "tipo": "practica", "duracion": 20,
                "tecnica": {
                    "titulo": "El artículo definido",
                    "teoria": "Los artículos definidos determinan un sustantivo conocido: el, la, los, las.",
                    "explicacion": "Concuerdan en género y número con el sustantivo: el niño, la niña, los niños, las niñas.",
                    "regla": "Masculino sing. el / plural los; femenino sing. la / plural las.",
                    "ejemplo_correcto": "El niño, la niña, los niños, las niñas.",
                    "ejemplo_incorrecto": "La niño, el niña.",
                },
                "ejercicios": [
                    ej("Completa: ___ casa es grande.",
                       [("El", False, "'Casa' es femenino."),
                        ("La", True, "'Casa' es femenino singular."),
                        ("Los", False, "'Casa' es singular, no plural.")],
                       "Femenino singular → la."),
                    ej("Completa: ___ niños juegan.",
                       [("El", False, "'Niños' es plural."),
                        ("La", False, "'Niños' es masculino plural."),
                        ("Los", True, "'Niños' es masculino plural.")],
                       "Masculino plural → los."),
                ],
            },
            {
                "titulo": "El artículo indefinido",
                "contenido": (
                    "Los artículos indefinidos son: un, una, unos, unas. Concuerdan en género y número "
                    "con el sustantivo y presentan algo no identificado previamente."
                ),
                "tipo": "practica", "duracion": 20,
                "tecnica": {
                    "titulo": "El artículo indefinido",
                    "teoria": "Los artículos indefinidos presentan el sustantivo como no conocido: un, una, unos, unas.",
                    "explicacion": "Concuerdan en género y número con el sustantivo: un perro, una flor, unos perros, unas flores.",
                    "regla": "Masculino sing. un / plural unos; femenino sing. una / plural unas.",
                    "ejemplo_correcto": "Un perro, una flor, unos perros, unas flores.",
                    "ejemplo_incorrecto": "Una perro, un flor.",
                },
                "ejercicios": [
                    ej("Completa: ___ perro ladra.",
                       [("Un", True, "'Perro' es masculino singular."),
                        ("Una", False, "'Perro' es masculino, no femenino."),
                        ("Unos", False, "'Perro' es singular.")],
                       "Masculino singular → un."),
                    ej("Completa: ___ flores son bonitas.",
                       [("Un", False, "'Flores' es plural."),
                        ("Una", False, "'Flores' es plural femenino."),
                        ("Unas", True, "'Flores' es femenino plural.")],
                       "Femenino plural → unas."),
                ],
            },
        ],
    },
    # ============ MÓDULO 5: El adjetivo y la concordancia (bloque D) ============
    {
        "titulo": "Gramática A1 · El adjetivo y la concordancia",
        "descripcion": "Adjetivo calificativo, concordancia de género y número, posición.",
        "orden": 5, "bloque": "D",
        "lecciones": [
            {
                "titulo": "El adjetivo calificativo",
                "contenido": (
                    "El adjetivo calificativo expresa una cualidad del sustantivo: grande, pequeño, "
                    "rojo, feliz, alto. Suele acompañarlo y aportar información sobre él."
                ),
                "tipo": "teoria", "duracion": 20,
                "tecnica": {
                    "titulo": "El adjetivo calificativo",
                    "teoria": "El adjetivo calificativo expresa cualidades o propiedades del sustantivo.",
                    "explicacion": "Ejemplos: casa grande, perro feliz, flor roja. El adjetivo puede ir delante o detrás del sustantivo.",
                    "regla": "El adjetivo califica al sustantivo indicando una cualidad.",
                    "ejemplo_correcto": "Casa grande, perro feliz, flor roja.",
                    "ejemplo_incorrecto": "Casa (sin adjetivo) — no aporta cualidad.",
                },
                "ejercicios": [
                    ej("En 'casa grande', el adjetivo es…",
                       [("Casa.", False, "'Casa' es el sustantivo."),
                        ("Grande.", True, "'Grande' expresa una cualidad de la casa."),
                        ("Ninguno.", False, "Sí hay adjetivo: grande.")],
                       "El adjetivo expresa cualidad."),
                    ej("En 'perro feliz', el adjetivo es…",
                       [("Perro.", False, "'Perro' es el sustantivo."),
                        ("Feliz.", True, "'Feliz' expresa una cualidad del perro."),
                        ("Ninguno.", False, "Sí hay adjetivo: feliz.")],
                       "El adjetivo expresa cualidad."),
                ],
            },
            {
                "titulo": "Concordancia de género y número",
                "contenido": (
                    "El adjetivo debe concordar en género y número con el sustantivo: "
                    "'niño alto', 'niña alta', 'niños altos', 'niñas altas'."
                ),
                "tipo": "practica", "duracion": 25,
                "tecnica": {
                    "titulo": "Concordancia de género y número",
                    "teoria": "El adjetivo concuerda con el sustantivo en género y número.",
                    "explicacion": "Masculino singular -o, femenino singular -a, masculino plural -os, femenino plural -as (adjetivos de 4 terminaciones).",
                    "regla": "El adjetivo copia género y número del sustantivo.",
                    "ejemplo_correcto": "Niño alto, niña alta, niños altos, niñas altas.",
                    "ejemplo_incorrecto": "Niño alta, niñas altos.",
                },
                "ejercicios": [
                    ej("Completa: 'las casas ___'",
                       [("alto.", False, "'Casas' es femenino plural."),
                        ("altas.", True, "Femenino plural: -as."),
                        ("altos.", False, "Masculino plural: -os.")],
                       "Femenino plural → -as."),
                    ej("Completa: 'el niño ___'",
                       [("alta.", False, "'Niño' es masculino singular."),
                        ("altos.", False, "'Niño' es singular."),
                        ("alto.", True, "Masculino singular: -o.")],
                       "Masculino singular → -o."),
                ],
            },
            {
                "titulo": "Posición del adjetivo",
                "contenido": (
                    "En castellano el adjetivo suele ir detrás del sustantivo: 'coche rojo', 'mesa grande'. "
                    "A veces va delante por énfasis o valor expresivo ('gran hombre')."
                ),
                "tipo": "teoria", "duracion": 15,
                "tecnica": {
                    "titulo": "Posición del adjetivo",
                    "teoria": "El adjetivo puede ir antes o después del sustantivo, pero el orden habitual es sustantivo + adjetivo.",
                    "explicacion": "Detrás: 'coche rojo', 'mesa grande'. Delante: 'gran hombre' (valor expresivo).",
                    "regla": "Orden habitual: sustantivo + adjetivo.",
                    "ejemplo_correcto": "Coche rojo, mesa grande.",
                    "ejemplo_incorrecto": "Rojo coche (posible pero marcado).",
                },
                "ejercicios": [
                    ej("¿Cuál es el orden habitual del adjetivo en castellano?",
                       [("Adjetivo + sustantivo.", False, "Posible pero marcado."),
                        ("Sustantivo + adjetivo.", True, "Es el orden no marcado."),
                        ("Da igual siempre.", False, "Hay un orden preferente.")],
                       "Orden habitual: sustantivo + adjetivo."),
                ],
            },
        ],
    },
    # ============ MÓDULO 6: El verbo: presente de indicativo (bloque E) ============
    {
        "titulo": "Gramática A1 · El verbo: presente de indicativo",
        "descripcion": "Ser, estar, tener y las tres conjugaciones regulares en presente.",
        "orden": 6, "bloque": "E",
        "lecciones": [
            {
                "titulo": "Los verbos ser, estar y tener",
                "contenido": (
                    "Ser: yo soy, tú eres, él es. Estar: yo estoy, tú estás, él está. "
                    "Tener: yo tengo, tú tienes, él tiene. Son tres verbos irregulares muy frecuentes."
                ),
                "tipo": "teoria", "duracion": 30,
                "tecnica": {
                    "titulo": "Los verbos ser, estar y tener",
                    "teoria": "Ser, estar y tener son tres verbos irregulares básicos en castellano.",
                    "explicacion": "Ser expresa identidad, origen y nacionalidad. Estar expresa estado y lugar. Tener expresa posesión.",
                    "regla": "Soy/eres/es; estoy/estás/está; tengo/tienes/tiene.",
                    "ejemplo_correcto": "Soy español. Estoy en casa. Tengo un perro.",
                    "ejemplo_incorrecto": "Estoy español (uso incorrecto de estar).",
                },
                "ejercicios": [
                    ej("Yo ___ español.",
                       [("soy", True, "Ser se usa para nacionalidad."),
                        ("estoy", False, "Estar no se usa para nacionalidad."),
                        ("tengo", False, "Tener expresa posesión, no nacionalidad.")],
                       "Nacionalidad → ser."),
                    ej("Yo ___ en casa.",
                       [("soy", False, "Ser no indica lugar."),
                        ("estoy", True, "Estar se usa para lugar."),
                        ("tengo", False, "Tener expresa posesión.")],
                       "Lugar → estar."),
                    ej("Yo ___ un perro.",
                       [("soy", False, "Ser no expresa posesión."),
                        ("estoy", False, "Estar no expresa posesión."),
                        ("tengo", True, "Tener se usa para posesión.")],
                       "Posesión → tener."),
                ],
            },
            {
                "titulo": "Verbos regulares -ar",
                "contenido": "Hablar: yo hablo, tú hablas, él habla, nosotros hablamos, vosotros habláis, ellos hablan.",
                "tipo": "practica", "duracion": 25,
                "tecnica": {
                    "titulo": "Verbos regulares -ar",
                    "teoria": "Los verbos en -ar forman el presente añadiendo -o, -as, -a, -amos, -áis, -an.",
                    "explicacion": "Modelo: hablar → hablo, hablas, habla, hablamos, habláis, hablan.",
                    "regla": "Raíz + -o, -as, -a, -amos, -áis, -an.",
                    "ejemplo_correcto": "Yo hablo, tú hablas, él habla.",
                    "ejemplo_incorrecto": "Yo hablas (concordancia incorrecta).",
                },
                "ejercicios": [
                    ej("Yo ___ español.",
                       [("hablo", True, "1.ª persona singular de hablar."),
                        ("hablas", False, "2.ª persona singular."),
                        ("habla", False, "3.ª persona singular.")],
                       "1.ª sing. -ar → -o."),
                    ej("Tú ___ inglés.",
                       [("hablo", False, "1.ª persona singular."),
                        ("hablas", True, "2.ª persona singular de hablar."),
                        ("habla", False, "3.ª persona singular.")],
                       "2.ª sing. -ar → -as."),
                ],
            },
            {
                "titulo": "Verbos regulares -er",
                "contenido": "Comer: yo como, tú comes, él come, nosotros comemos, vosotros coméis, ellos comen.",
                "tipo": "practica", "duracion": 25,
                "tecnica": {
                    "titulo": "Verbos regulares -er",
                    "teoria": "Los verbos en -er forman el presente añadiendo -o, -es, -e, -emos, -éis, -en.",
                    "explicacion": "Modelo: comer → como, comes, come, comemos, coméis, comen.",
                    "regla": "Raíz + -o, -es, -e, -emos, -éis, -en.",
                    "ejemplo_correcto": "Yo como, tú comes, él come.",
                    "ejemplo_incorrecto": "Yo comes (concordancia incorrecta).",
                },
                "ejercicios": [
                    ej("Yo ___ una manzana.",
                       [("como", True, "1.ª persona singular de comer."),
                        ("comes", False, "2.ª persona singular."),
                        ("come", False, "3.ª persona singular.")],
                       "1.ª sing. -er → -o."),
                ],
            },
            {
                "titulo": "Verbos regulares -ir",
                "contenido": "Vivir: yo vivo, tú vives, él vive, nosotros vivimos, vosotros vivís, ellos viven.",
                "tipo": "practica", "duracion": 25,
                "tecnica": {
                    "titulo": "Verbos regulares -ir",
                    "teoria": "Los verbos en -ir forman el presente añadiendo -o, -es, -e, -imos, -ís, -en.",
                    "explicacion": "Modelo: vivir → vivo, vives, vive, vivimos, vivís, viven.",
                    "regla": "Raíz + -o, -es, -e, -imos, -ís, -en.",
                    "ejemplo_correcto": "Yo vivo, tú vives, él vive.",
                    "ejemplo_incorrecto": "Yo vives (concordancia incorrecta).",
                },
                "ejercicios": [
                    ej("Yo ___ en Madrid.",
                       [("vivo", True, "1.ª persona singular de vivir."),
                        ("vives", False, "2.ª persona singular."),
                        ("vive", False, "3.ª persona singular.")],
                       "1.ª sing. -ir → -o."),
                ],
            },
        ],
    },
    # ============ MÓDULO 7: La oración simple (bloque B) ============
    {
        "titulo": "Gramática A1 · La oración simple",
        "descripcion": "Sujeto y predicado, tipos de oración y orden de los elementos.",
        "orden": 7, "bloque": "B",
        "lecciones": [
            {
                "titulo": "Sujeto y predicado",
                "contenido": "El sujeto es quien realiza la acción o de quien se dice algo. El predicado es lo que se dice del sujeto.",
                "tipo": "teoria", "duracion": 20,
                "tecnica": {
                    "titulo": "Sujeto y predicado",
                    "teoria": "Toda oración tiene sujeto y predicado.",
                    "explicacion": "Sujeto: ser del que se habla. Predicado: lo que se dice del sujeto (verbo + complementos).",
                    "regla": "Sujeto + Predicado.",
                    "ejemplo_correcto": "'El niño come pan': sujeto 'el niño', predicado 'come pan'.",
                    "ejemplo_incorrecto": "Confundir el sujeto con el complemento directo.",
                },
                "ejercicios": [
                    ej("En 'El niño come pan', el sujeto es…",
                       [("El niño.", True, "Realiza la acción de comer."),
                        ("Come pan.", False, "Eso es el predicado."),
                        ("Pan.", False, "Es el complemento directo.")],
                       "El sujeto realiza la acción."),
                ],
            },
            {
                "titulo": "Oración afirmativa, negativa e interrogativa",
                "contenido": "Afirmativa: 'Tú hablas'. Negativa: 'Tú no hablas'. Interrogativa: '¿Hablas tú?'.",
                "tipo": "teoria", "duracion": 20,
                "tecnica": {
                    "titulo": "Tipos de oración según la modalidad",
                    "teoria": "Las oraciones pueden ser afirmativas, negativas o interrogativas.",
                    "explicacion": "Negativa: lleva 'no' ante el verbo. Interrogativa: lleva signos de interrogación y suele invertir el orden.",
                    "regla": "Afirmativa (sin marca), negativa (+ no), interrogativa (¿…?).",
                    "ejemplo_correcto": "Tú hablas / Tú no hablas / ¿Hablas tú?",
                    "ejemplo_incorrecto": "¿Tú no hablas? (es interrogativa negativa, no simple).",
                },
                "ejercicios": [
                    ej("'Tú no hablas' es una oración…",
                       [("Afirmativa.", False, "No afirma."),
                        ("Negativa.", True, "Lleva el adverbio 'no'."),
                        ("Interrogativa.", False, "No lleva signos de interrogación.")],
                       "Adverbio 'no' → negativa."),
                    ej("'¿Hablas tú?' es una oración…",
                       [("Afirmativa.", False, "Lleva signos de interrogación."),
                        ("Negativa.", False, "No lleva 'no'."),
                        ("Interrogativa.", True, "Lleva signos de interrogación.")],
                       "Signos ¿? → interrogativa."),
                ],
            },
            {
                "titulo": "El orden de la oración",
                "contenido": "El orden habitual es Sujeto + Verbo + Complemento: 'El niño come pan'.",
                "tipo": "teoria", "duracion": 15,
                "tecnica": {
                    "titulo": "El orden de la oración",
                    "teoria": "El castellano tiende al orden SVO (Sujeto-Verbo-Objeto).",
                    "explicacion": "El orden no marcado es Sujeto + Verbo + Complemento; otros órdenes son posibles por énfasis.",
                    "regla": "Orden habitual: Sujeto + Verbo + Complemento.",
                    "ejemplo_correcto": "El niño come pan.",
                    "ejemplo_incorrecto": "Pan come el niño (posible pero marcado).",
                },
                "ejercicios": [
                    ej("¿Cuál es el orden habitual de la oración en castellano?",
                       [("Sujeto + Verbo + Complemento.", True, "Es el orden no marcado (SVO)."),
                        ("Verbo + Sujeto + Complemento.", False, "Posible pero marcado."),
                        ("Complemento + Verbo + Sujeto.", False, "Posible pero marcado.")],
                       "SVO es el orden habitual."),
                ],
            },
        ],
    },
    # ============ MÓDULO 8: Preposiciones y adverbios básicos (bloque B) ============
    {
        "titulo": "Gramática A1 · Preposiciones y adverbios básicos",
        "descripcion": "Preposiciones de lugar; adverbios de tiempo y cantidad.",
        "orden": 8, "bloque": "B",
        "lecciones": [
            {
                "titulo": "Preposiciones de lugar",
                "contenido": "En, sobre, bajo, entre, junto a, dentro de, fuera de.",
                "tipo": "practica", "duracion": 20,
                "tecnica": {
                    "titulo": "Preposiciones de lugar",
                    "teoria": "Las preposiciones de lugar indican ubicación: en, sobre, bajo, entre, junto a.",
                    "explicacion": "En (interior), sobre (encima), bajo (debajo), entre (en medio), junto a (al lado).",
                    "regla": "En / sobre / bajo / entre / junto a.",
                    "ejemplo_correcto": "El libro está sobre la mesa.",
                    "ejemplo_incorrecto": "El libro está encima de sobre la mesa (redundante).",
                },
                "ejercicios": [
                    ej("El libro está ___ la mesa.",
                       [("en", False, "'En' indica interior, no encima."),
                        ("sobre", True, "Sobre indica encima de la mesa."),
                        ("bajo", False, "Bajo indica debajo.")],
                       "Encima → sobre."),
                ],
            },
            {
                "titulo": "Adverbios de tiempo",
                "contenido": "Hoy, ayer, mañana, ahora, después, antes.",
                "tipo": "practica", "duracion": 15,
                "tecnica": {
                    "titulo": "Adverbios de tiempo",
                    "teoria": "Los adverbios de tiempo sitúan la acción en el tiempo: hoy, ayer, mañana, ahora.",
                    "explicacion": "Ayer (pasado), hoy (presente), mañana (futuro), ahora (presente inmediato).",
                    "regla": "Ayer / hoy / mañana / ahora.",
                    "ejemplo_correcto": "Hoy es lunes; mañana es martes.",
                    "ejemplo_incorrecto": "Mañana es lunes (si hoy es lunes).",
                },
                "ejercicios": [
                    ej("Si hoy es lunes, ___ es martes.",
                       [("ayer", False, "Ayer sería domingo."),
                        ("mañana", True, "Mañana es el día siguiente."),
                        ("ahora", False, "Ahora es el momento presente, no un día.")],
                       "Día siguiente → mañana."),
                ],
            },
            {
                "titulo": "Adverbios de cantidad",
                "contenido": "Muy, mucho, poco, bastante, demasiado.",
                "tipo": "practica", "duracion": 15,
                "tecnica": {
                    "titulo": "Adverbios de cantidad",
                    "teoria": "Los adverbios de cantidad expresan grado o intensidad: muy, mucho, poco, bastante.",
                    "explicacion": "Muy + adjetivo/adverbio ('muy caliente'); mucho/poco + verbo o sustantivo ('trabaja mucho').",
                    "regla": "Muy modifica adjetivos; mucho/poco modifican verbos o sustantivos.",
                    "ejemplo_correcto": "El café está muy caliente.",
                    "ejemplo_incorrecto": "El café está mucho caliente.",
                },
                "ejercicios": [
                    ej("El café está ___ caliente.",
                       [("muy", True, "Muy modifica al adjetivo caliente."),
                        ("mucho", False, "Mucho no modifica adjetivos en este uso."),
                        ("poco", False, "Poco cambiaría el sentido.")],
                       "Adjetivo → muy."),
                ],
            },
        ],
    },
]


# ---------------------------------------------------------------------------
# Evaluación final
# ---------------------------------------------------------------------------

PREGUNTAS_FINALES = [
    {"enunciado": "El sustantivo 'niño' es…",
     "opciones": ["Masculino singular.", "Femenino singular.", "Masculino plural."],
     "respuesta_correcta": "Masculino singular."},
    {"enunciado": "El plural de 'libro' es…",
     "opciones": ["Libros.", "Libroes.", "Libros y libroes."],
     "respuesta_correcta": "Libros."},
    {"enunciado": "Completa: ___ casa es grande.",
     "opciones": ["El", "La", "Los"],
     "respuesta_correcta": "La"},
    {"enunciado": "Completa: ___ perro ladra.",
     "opciones": ["Un", "Una", "Unos"],
     "respuesta_correcta": "Un"},
    {"enunciado": "En 'casa grande', el adjetivo es…",
     "opciones": ["Casa.", "Grande.", "Ninguno."],
     "respuesta_correcta": "Grande."},
    {"enunciado": "Completa: 'las casas ___'",
     "opciones": ["alto.", "altas.", "altos."],
     "respuesta_correcta": "altas."},
    {"enunciado": "Yo ___ español.",
     "opciones": ["soy", "estoy", "tengo"],
     "respuesta_correcta": "soy"},
    {"enunciado": "Yo ___ en casa.",
     "opciones": ["soy", "estoy", "tengo"],
     "respuesta_correcta": "estoy"},
    {"enunciado": "En 'El niño come pan', el sujeto es…",
     "opciones": ["El niño.", "Come pan.", "Pan."],
     "respuesta_correcta": "El niño."},
    {"enunciado": "El libro está ___ la mesa.",
     "opciones": ["en", "sobre", "bajo"],
     "respuesta_correcta": "sobre"},
]


# ---------------------------------------------------------------------------
# Lógica
# ---------------------------------------------------------------------------

def run():
    aplicar = "--apply" in sys.argv
    print(f"=== GENERADOR GRAMÁTICA A1  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

    curso = Curso.objects.filter(id=CURSO_ID).first()
    if not curso:
        print(f"[ERROR] Curso id={CURSO_ID} no existe. Aborto.")
        return

    print(f"Curso destino: id={curso.id} | {curso.titulo} | nivel={curso.nivel} | estado={curso.estado}\n")

    stats = {"mod_ok": 0, "mod_skip": 0, "lec_ok": 0, "lec_skip": 0,
             "tec_ok": 0, "tec_skip": 0, "ej_ok": 0, "ej_skip": 0,
             "ev_ok": 0, "ev_skip": 0, "pr_ok": 0, "pr_skip": 0}

    try:
        with transaction.atomic():
            numero_actual = NUMERO_BASE

            for mod_data in MODULOS:
                modulo, created = Modulo.objects.get_or_create(
                    curso=curso,
                    titulo=mod_data["titulo"],
                    defaults={
                        "descripcion": mod_data["descripcion"],
                        "orden": mod_data["orden"],
                    },
                )
                stats["mod_ok" if created else "mod_skip"] += 1
                print(f"[{'OK' if created else 'SKIP'}] Módulo orden={mod_data['orden']} id={modulo.id} — {mod_data['titulo']}")

                # FIX 1: enumerate para tener el orden como entero
                for idx, lec_data in enumerate(mod_data["lecciones"], start=1):
                    leccion, created_l = Leccion.objects.get_or_create(
                        modulo=modulo,
                        titulo=lec_data["titulo"],
                        defaults={
                            "contenido": lec_data["contenido"],
                            "tipo": lec_data["tipo"],
                            "orden": idx,  # FIX 1: entero, no string
                            "duracion_estimada": lec_data["duracion"],
                            "puntos": 100,
                        },
                    )
                    stats["lec_ok" if created_l else "lec_skip"] += 1
                    print(f"    [{'OK' if created_l else 'SKIP'}] Lección id={leccion.id} orden={idx} — {lec_data['titulo']}")

                    tec_data = lec_data["tecnica"]
                    tecnica, created_t = TecnicaGramatical.objects.get_or_create(
                        numero=numero_actual,
                        defaults={
                            "bloque": mod_data["bloque"],
                            "titulo": tec_data["titulo"],
                            "teoria": tec_data["teoria"],
                            "explicacion": tec_data["explicacion"],
                            "regla": tec_data["regla"],
                            "ejemplo_correcto": tec_data["ejemplo_correcto"],
                            "ejemplo_incorrecto": tec_data["ejemplo_incorrecto"],
                            "nivel": "basico",
                            "modulo": "a1",
                        },
                    )
                    stats["tec_ok" if created_t else "tec_skip"] += 1
                    print(f"        [{'OK' if created_t else 'SKIP'}] Técnica nº={numero_actual} id={tecnica.id} — {tec_data['titulo']}")

                    for orden_ej, payload in enumerate(lec_data["ejercicios"], start=1):
                        ejercicio, created_e = EjercicioGramatical.objects.get_or_create(
                            tecnica=tecnica,
                            orden=orden_ej,
                            defaults={"tipo": 1, "payload": payload},
                        )
                        stats["ej_ok" if created_e else "ej_skip"] += 1
                        print(f"            [{'OK' if created_e else 'SKIP'}] Ejercicio id={ejercicio.id} orden={orden_ej} — {payload['enunciado'][:50]}")

                    numero_actual += 1

            # Evaluación final
            evaluacion, created_ev = EvaluacionCurso.objects.get_or_create(
                curso=curso,
                titulo=EVAL_TITULO,
                defaults={
                    "descripcion": "Evaluación final del bloque de Gramática Castellana A1.",
                    "tipo": "final",
                    "preguntas_por_evaluacion": 10,
                    "tiempo_limite": 30,
                    "puntaje_maximo": 100,
                    "intentos_permitidos": 1,
                },
            )
            stats["ev_ok" if created_ev else "ev_skip"] += 1
            print(f"\n[{'OK' if created_ev else 'SKIP'}] Evaluación id={evaluacion.id} — {EVAL_TITULO}")

            for i, p in enumerate(PREGUNTAS_FINALES, start=1):
                pregunta, created_p = PreguntaEvaluacion.objects.get_or_create(
                    evaluacion=evaluacion,
                    orden=i,
                    defaults={
                        "enunciado": p["enunciado"],
                        "tipo": "multiple_choice",
                        "opciones": p["opciones"],
                        "respuesta_correcta": p["respuesta_correcta"],
                        "puntaje": 10,
                    },
                )
                stats["pr_ok" if created_p else "pr_skip"] += 1
                print(f"    [{'OK' if created_p else 'SKIP'}] Pregunta orden={i} id={pregunta.id} — {p['enunciado'][:50]}")

            # FIX 2: en dry-run, revertir la transacción al final
            if not aplicar:
                transaction.set_rollback(True)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        raise

    # Resumen fuera del bloque atomic (usa stats, sin ORM)
    print("\n" + "=" * 70)
    print("RESUMEN")
    print("=" * 70)
    print(f"  Módulos:    +{stats['mod_ok']} nuevos, {stats['mod_skip']} ya existían")
    print(f"  Lecciones:  +{stats['lec_ok']} nuevas, {stats['lec_skip']} ya existían")
    print(f"  Técnicas:   +{stats['tec_ok']} nuevas, {stats['tec_skip']} ya existían")
    print(f"  Ejercicios: +{stats['ej_ok']} nuevos, {stats['ej_skip']} ya existían")
    print(f"  Evaluación: +{stats['ev_ok']} nueva,  {stats['ev_skip']} ya existía")
    print(f"  Preguntas:  +{stats['pr_ok']} nuevas, {stats['pr_skip']} ya existían")

    if not aplicar:
        print("\n[DRY-RUN] Transacción revertida. No se ha escrito nada.")
        print("Ejecuta con --apply para persistir.")
if __name__ == "__main__":
    run()
