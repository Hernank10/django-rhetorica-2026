# scripts/_gen_morfologia_basico.py
# Reescribe Course 13 "Morfología" con contenido real A1.
# Idempotente. Dry-run por defecto.
# Uso:
#   python scripts\_gen_morfologia_basico.py           # dry-run
#   python scripts\_gen_morfologia_basico.py --apply   # aplica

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

CURSO_ID = 13


def mc(enunciado, opciones, correcta, retro, pista):
    return {
        "enunciado": enunciado,
        "opciones": opciones,
        "respuesta_correcta": correcta,
        "retroalimentacion_adaptativa": retro,
        "pista": pista,
    }


MODULOS = [
    # ============ MÓDULO 1: La estructura de la palabra ============
    {
        "orden": 1,
        "titulo": "La estructura de la palabra",
        "descripcion": "Lexema, morfema, prefijos y sufijos.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Lexema y morfema", "tipo": "teoria",
                "contenido": (
                    "<h2>Lexema y morfema</h2>"
                    "<p><b>Lexema</b> (o raíz): parte de la palabra que aporta el significado básico. "
                    "Se mantiene en toda la familia de palabras: <i>pan, panadero, panadería</i> "
                    "comparten el lexema <b>pan-</b>.</p>"
                    "<p><b>Morfema</b>: unidad mínima con significado gramatical. Puede ser:</p>"
                    "<ul><li><b>Flexivo</b>: género, número (niñ-o, niñ-a, niñ-o-s).</li>"
                    "<li><b>Derivativo</b>: prefijos y sufijos (des-hacer, pan-adero).</li></ul>"
                ),
                "ejercicios": [
                    ("Lexema: 'pan' en familia",
                     mc("¿Cuál es el lexema de la palabra 'panadero'?",
                        ["pan-", "-adero", "panadero"], "pan-",
                        "El lexema o raíz es 'pan-', que aporta el significado básico.",
                        "La parte que se mantiene de 'pan'.")),
                    ("Morfema: género en 'niño'",
                     mc("En 'niño' y 'niña', ¿qué cambia?",
                        ["el lexema", "el morfema de género", "el significado"],
                        "el morfema de género",
                        "El lexema 'niñ-' es igual. Cambia el morfema -o (masc.) / -a (fem.).",
                        "La vocal final.")),
                    ("Morfema: número",
                     mc("En 'libro' y 'libros', ¿qué morfema se añade?",
                        ["de género", "de número", "de tiempo"], "de número",
                        "El morfema -s marca plural (número).",
                        "Indica 'más de uno'.")),
                ],
            },
            {
                "orden": 2, "titulo": "Prefijos", "tipo": "teoria",
                "contenido": (
                    "<h2>Prefijos</h2>"
                    "<p><b>Prefijo</b>: morfema que se coloca <b>delante</b> del lexema.</p>"
                    "<ul>"
                    "<li><b>re-</b>: repetición (rehacer = volver a hacer).</li>"
                    "<li><b>des-</b>: negación o contrario (deshacer = lo contrario de hacer).</li>"
                    "<li><b>in- / im-</b>: negación (imposible = no posible).</li>"
                    "<li><b>pre-</b>: anterioridad (prehistoria = antes de la historia).</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Prefijo: 're-' en 'rehacer'",
                     mc("¿Qué significa el prefijo 're-' en 'rehacer'?",
                        ["volver a", "lo contrario", "antes de"], "volver a",
                        "'Re-' indica repetición: volver a hacer.",
                        "Hacer otra vez.")),
                    ("Prefijo: 'des-' en 'deshacer'",
                     mc("¿Qué significa el prefijo 'des-' en 'deshacer'?",
                        ["volver a", "lo contrario de", "antes de"], "lo contrario de",
                        "'Des-' indica negación o contrario.",
                        "Deshacer es lo opuesto a hacer.")),
                    ("Prefijo: 'im-' en 'imposible'",
                     mc("¿Qué significa el prefijo 'im-' en 'imposible'?",
                        ["negación", "repetición", "anterioridad"], "negación",
                        "'Im-' (variante de 'in-') indica negación: no posible.",
                        "Imposible = no posible.")),
                ],
            },
            {
                "orden": 3, "titulo": "Sufijos", "tipo": "practica",
                "contenido": (
                    "<h2>Sufijos</h2>"
                    "<p><b>Sufijo</b>: morfema que se coloca <b>detrás</b> del lexema.</p>"
                    "<ul>"
                    "<li><b>-ito/-ita</b>: diminutivo (librito = libro pequeño).</li>"
                    "<li><b>-ero/-era</b>: oficio o profesión (panadero = quien hace pan).</li>"
                    "<li><b>-ción</b>: acción o resultado (educación = acción de educar).</li>"
                    "<li><b>-ble</b>: posibilidad (amable = que se puede amar).</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Sufijo: '-ito' en 'librito'",
                     mc("¿Qué significa el sufijo '-ito' en 'librito'?",
                        ["aumentativo", "diminutivo", "despectivo"], "diminutivo",
                        "'-ito' es un sufijo diminutivo: libro pequeño.",
                        "Libro pequeño.")),
                    ("Sufijo: '-ero' en 'panadero'",
                     mc("¿Qué indica el sufijo '-ero' en 'panadero'?",
                        ["oficio", "lugar", "acción"], "oficio",
                        "'-ero' indica oficio o profesión: quien hace pan.",
                        "Persona que trabaja en algo.")),
                    ("Sufijo: '-ción' en 'educación'",
                     mc("¿Qué indica el sufijo '-ción' en 'educación'?",
                        ["acción o resultado", "diminutivo", "oficio"], "acción o resultado",
                        "'-ción' indica acción o resultado: acción de educar.",
                        "El acto de educar.")),
                ],
            },
        ],
    },
    # ============ MÓDULO 2: Clases de palabras ============
    {
        "orden": 2,
        "titulo": "Clases de palabras",
        "descripcion": "Variables e invariables, simples/derivadas/compuestas, familias léxicas.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Variables e invariables", "tipo": "teoria",
                "contenido": (
                    "<h2>Variables e invariables</h2>"
                    "<p><b>Palabras variables</b>: cambian de forma según género, número, tiempo, "
                    "persona. Son: sustantivo, adjetivo, verbo, artículo, pronombre, determinante.</p>"
                    "<p><b>Palabras invariables</b>: no cambian de forma. Son: adverbio, preposición, "
                    "conjunción, interjección.</p>"
                    "<p>Ejemplo: 'niño' → 'niña', 'niños', 'niñas' (variable). 'hoy' → 'hoy' "
                    "(invariable).</p>"
                ),
                "ejercicios": [
                    ("Variable: sustantivo",
                     mc("¿Cuál de estas palabras es variable?",
                        ["casa", "hoy", "muy"], "casa",
                        "'Casa' varía: casas, casita. 'Hoy' y 'muy' son invariables.",
                        "Puede cambiar de número.")),
                    ("Invariable: adverbio",
                     mc("¿Cuál de estas palabras es invariable?",
                        ["niño", "ayer", "libro"], "ayer",
                        "'Ayer' es adverbio, no cambia. 'Niño' y 'libro' varían en género/número.",
                        "Indica tiempo y no cambia.")),
                    ("Cambio de número",
                     mc("En 'el niño / los niños', ¿qué cambia?",
                        ["el género", "el número", "el tiempo"], "el número",
                        "Pasa de singular (niño) a plural (niños).",
                        "Singular → plural.")),
                ],
            },
            {
                "orden": 2, "titulo": "Simples, derivadas, compuestas", "tipo": "teoria",
                "contenido": (
                    "<h2>Simples, derivadas, compuestas</h2>"
                    "<ul>"
                    "<li><b>Simples</b>: un solo lexema (pan, sol, mar).</li>"
                    "<li><b>Derivadas</b>: lexema + prefijo o sufijo (panadero, deshacer).</li>"
                    "<li><b>Compuestas</b>: dos o más lexemas (sacacorchos, paraguas).</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Simple: 'pan'",
                     mc("¿Qué tipo de palabra es 'pan'?",
                        ["simple", "derivada", "compuesta"], "simple",
                        "'Pan' tiene un solo lexema: es simple.",
                        "Un solo lexema.")),
                    ("Derivada: 'panadero'",
                     mc("¿Qué tipo de palabra es 'panadero'?",
                        ["simple", "derivada", "compuesta"], "derivada",
                        "'Panadero' = pan + -adero: lexema + sufijo.",
                        "Lleva un sufijo.")),
                    ("Compuesta: 'sacacorchos'",
                     mc("¿Qué tipo de palabra es 'sacacorchos'?",
                        ["simple", "derivada", "compuesta"], "compuesta",
                        "'Sacacorchos' = saca + corchos: dos lexemas.",
                        "Tiene dos palabras unidas.")),
                ],
            },
            {
                "orden": 3, "titulo": "Familias léxicas", "tipo": "practica",
                "contenido": (
                    "<h2>Familias léxicas</h2>"
                    "<p>Una <b>familia léxica</b> es un conjunto de palabras que comparten el mismo "
                    "lexema: pan, panadero, panadería, panecillo.</p>"
                    "<p>No confundir con palabras que solo suenan parecido: 'pan' y 'pantalón' "
                    "comparten sonido pero NO son familia (no comparten lexema).</p>"
                ),
                "ejercicios": [
                    ("Familia de 'pan'",
                     mc("¿Cuál pertenece a la familia de 'pan'?",
                        ["panadería", "pantalón", "pantalla"], "panadería",
                        "'Panadería' comparte el lexema 'pan-'.",
                        "Lugar donde se hace pan.")),
                    ("NO familia de 'pan'",
                     mc("¿Cuál NO pertenece a la familia de 'pan'?",
                        ["panadero", "pantalón", "panecillo"], "pantalón",
                        "'Pantalón' solo comparte sonido inicial; su lexema es 'pantalón'.",
                        "Prenda de vestir.")),
                    ("Comparten lexema",
                     mc("¿Qué comparten las palabras de una familia léxica?",
                        ["el lexema", "el sufijo", "el prefijo"], "el lexema",
                        "Toda la familia comparte el mismo lexema o raíz.",
                        "La raíz de la palabra.")),
                ],
            },
        ],
    },
    # ============ MÓDULO 3: Formación de palabras ============
    {
        "orden": 3,
        "titulo": "Formación de palabras",
        "descripcion": "Derivación, composición y parasíntesis.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Derivación", "tipo": "teoria",
                "contenido": (
                    "<h2>Derivación</h2>"
                    "<p>La <b>derivación</b> es la formación de palabras añadiendo prefijos o "
                    "sufijos a un lexema.</p>"
                    "<ul>"
                    "<li><b>Prefijación</b>: des-hacer, re-hacer.</li>"
                    "<li><b>Sufijación</b>: pan-adero, libr-ito.</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Derivación: prefijación",
                     mc("¿Cómo se forma 'deshacer'?",
                        ["con prefijo", "con sufijo", "con dos lexemas"], "con prefijo",
                        "'Des-hacer': el prefijo 'des-' se añade al lexema 'hacer'.",
                        "Empieza por des-.")),
                    ("Derivación: sufijación",
                     mc("¿Cómo se forma 'panadero'?",
                        ["con prefijo", "con sufijo", "con dos lexemas"], "con sufijo",
                        "'Pan-adero': el sufijo '-adero' se añade al lexema 'pan'.",
                        "Termina en -ero.")),
                    ("Derivación: prefijo + sufijo",
                     mc("'Des-templ-ado' es una palabra formada por…",
                        ["solo prefijo", "solo sufijo", "prefijo y sufijo"], "prefijo y sufijo",
                        "Tiene prefijo (des-) y sufijo (-ado).",
                        "Empieza por des- y termina en -ado.")),
                ],
            },
            {
                "orden": 2, "titulo": "Composición", "tipo": "teoria",
                "contenido": (
                    "<h2>Composición</h2>"
                    "<p>La <b>composición</b> forma palabras uniendo <b>dos o más lexemas</b>.</p>"
                    "<ul>"
                    "<li>saca + corchos = sacacorchos</li>"
                    "<li>para + aguas = paraguas</li>"
                    "<li>rompe + cabezas = rompecabezas</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Composición: 'paraguas'",
                     mc("¿Qué dos palabras forman 'paraguas'?",
                        ["para + aguas", "parar + guas", "pala + aguas"], "para + aguas",
                        "'Paraguas' = para + aguas (que para las aguas).",
                        "Para + aguas.")),
                    ("Composición: 'sacacorchos'",
                     mc("¿Qué dos palabras forman 'sacacorchos'?",
                        ["saca + corchos", "sacar + corcho", "sacac + orchos"], "saca + corchos",
                        "'Sacacorchos' = saca + corchos.",
                        "Saca + corchos.")),
                    ("Composición: dos lexemas",
                     mc("Una palabra compuesta tiene…",
                        ["un lexema", "dos o más lexemas", "solo sufijos"], "dos o más lexemas",
                        "La composición une dos o más lexemas.",
                        "Más de una raíz.")),
                ],
            },
            {
                "orden": 3, "titulo": "Parasíntesis", "tipo": "practica",
                "contenido": (
                    "<h2>Parasíntesis</h2>"
                    "<p>La <b>parasíntesis</b> combina <b>prefijo + lexema + sufijo</b> "
                    "en un solo proceso: des-templ-ado, en-lat-ado, a-tard-ecer.</p>"
                    "<p>No es lo mismo que prefijación + sufijación por separado, sino "
                    "que los tres elementos se añaden a la vez.</p>"
                ),
                "ejercicios": [
                    ("Parasíntesis: 'des-templ-ado'",
                     mc("¿Cómo se forma 'des-templ-ado'?",
                        ["prefijo + lexema", "lexema + sufijo", "prefijo + lexema + sufijo"],
                        "prefijo + lexema + sufijo",
                        "Tiene prefijo (des-), lexema (templ-) y sufijo (-ado).",
                        "Los tres elementos.")),
                    ("Parasíntesis: 'en-lat-ado'",
                     mc("¿Qué tipo de formación es 'en-lat-ado'?",
                        ["derivación", "composición", "parasíntesis"], "parasíntesis",
                        "Tiene prefijo (en-), lexema (lat-) y sufijo (-ado).",
                        "Prefijo + lexema + sufijo.")),
                    ("Parasíntesis: definición",
                     mc("La parasíntesis combina…",
                        ["dos lexemas", "prefijo + lexema + sufijo", "solo sufijos"],
                        "prefijo + lexema + sufijo",
                        "Los tres elementos se añaden simultáneamente.",
                        "Prefijo, lexema y sufijo.")),
                ],
            },
        ],
    },
    # ============ MÓDULO 4: Pronombres y determinantes ============
    {
        "orden": 4,
        "titulo": "Pronombres y determinantes",
        "descripcion": "Pronombres personales, artículos/demostrativos/posesivos, numerales e indefinidos.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Pronombres personales", "tipo": "teoria",
                "contenido": (
                    "<h2>Pronombres personales</h2>"
                    "<p>Los <b>pronombres personales</b> sustituyen al sustantivo y designan a las "
                    "personas del discurso:</p>"
                    "<ul>"
                    "<li>1.ª persona: yo (sing.), nosotros/as (plural).</li>"
                    "<li>2.ª persona: tú (sing.), vosotros/as (plural).</li>"
                    "<li>3.ª persona: él/ella (sing.), ellos/as (plural).</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("1.ª persona singular",
                     mc("¿Cuál es el pronombre de 1.ª persona singular?",
                        ["yo", "tú", "él"], "yo",
                        "'Yo' es 1.ª persona singular.",
                        "El que habla de sí mismo.")),
                    ("3.ª persona plural",
                     mc("¿Cuál es el pronombre de 3.ª persona plural?",
                        ["nosotros", "vosotros", "ellos"], "ellos",
                        "'Ellos' es 3.ª persona plural.",
                        "Los otros.")),
                    ("2.ª persona singular",
                     mc("¿Cuál es el pronombre de 2.ª persona singular?",
                        ["yo", "tú", "él"], "tú",
                        "'Tú' es 2.ª persona singular.",
                        "El que escucha.")),
                ],
            },
            {
                "orden": 2, "titulo": "Artículos, demostrativos, posesivos", "tipo": "teoria",
                "contenido": (
                    "<h2>Determinantes</h2>"
                    "<p>Los <b>determinantes</b> acompañan al sustantivo y lo determinan:</p>"
                    "<ul>"
                    "<li><b>Artículos</b>: el, la, los, las, un, una, unos, unas.</li>"
                    "<li><b>Demostrativos</b>: este, ese, aquel (cercanía/media/distancia).</li>"
                    "<li><b>Posesivos</b>: mi, tu, su, nuestro, vuestro.</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Artículo definido",
                     mc("¿Cuál es un artículo definido?",
                        ["el", "este", "mi"], "el",
                        "'El' es artículo definido. 'Este' es demostrativo, 'mi' es posesivo.",
                        "Va antes del sustantivo.")),
                    ("Demostrativo",
                     mc("¿Cuál es un demostrativo?",
                        ["el", "este", "mi"], "este",
                        "'Este' indica cercanía (demostrativo).",
                        "Señala algo cercano.")),
                    ("Posesivo",
                     mc("¿Cuál es un posesivo?",
                        ["el", "este", "mi"], "mi",
                        "'Mi' indica posesión.",
                        "Mi casa, mi libro...")),
                ],
            },
            {
                "orden": 3, "titulo": "Numerales e indefinidos", "tipo": "practica",
                "contenido": (
                    "<h2>Numerales e indefinidos</h2>"
                    "<p><b>Numerales</b>: indican cantidad exacta u orden (uno, dos, tres; "
                    "primero, segundo).</p>"
                    "<p><b>Indefinidos</b>: indican cantidad imprecisa (algún, ningún, varios, "
                    "muchos, pocos).</p>"
                ),
                "ejercicios": [
                    ("Numeral cardinal",
                     mc("¿Cuál es un numeral cardinal?",
                        ["dos", "muchos", "algunos"], "dos",
                        "'Dos' indica cantidad exacta.",
                        "Cantidad exacta.")),
                    ("Indefinido",
                     mc("¿Cuál es un indefinido?",
                        ["tres", "muchos", "primero"], "muchos",
                        "'Muchos' indica cantidad imprecisa.",
                        "Cantidad no exacta.")),
                    ("Numeral ordinal",
                     mc("¿Cuál es un numeral ordinal?",
                        ["primero", "muchos", "algunos"], "primero",
                        "'Primero' indica orden.",
                        "Indica orden: 1.º.")),
                ],
            },
        ],
    },
]


PREGUNTAS_FINALES = [
    ("¿Cuál es el lexema de la palabra 'panadero'?",
     ["pan-", "-adero", "panadero"], "pan-"),
    ("¿Qué significa el prefijo 're-' en 'rehacer'?",
     ["volver a", "lo contrario", "antes de"], "volver a"),
    ("¿Qué significa el sufijo '-ito' en 'librito'?",
     ["aumentativo", "diminutivo", "despectivo"], "diminutivo"),
    ("¿Cuál de estas palabras es variable?",
     ["casa", "hoy", "muy"], "casa"),
    ("¿Qué tipo de palabra es 'panadero'?",
     ["simple", "derivada", "compuesta"], "derivada"),
    ("¿Cuál pertenece a la familia de 'pan'?",
     ["panadería", "pantalón", "pantalla"], "panadería"),
    ("¿Qué tipo de formación es 'sacacorchos'?",
     ["derivación", "composición", "parasíntesis"], "composición"),
    ("¿Cuál es el pronombre de 1.ª persona singular?",
     ["yo", "tú", "él"], "yo"),
    ("¿Cuál es un artículo definido?",
     ["el", "este", "mi"], "el"),
    ("¿Cuál es un numeral cardinal?",
     ["dos", "muchos", "algunos"], "dos"),
]


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== REWRITE MORFOLOGÍA  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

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
                titulo="Evaluación final — Morfología Básica",
                defaults={
                    "descripcion": "Evaluación final del curso Morfología Básica (A1).",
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