# scripts/_gen_sintaxis_basico.py
# Reescribe Course 14 "Sintaxis" con contenido real A1/B1.
# Incluye publicación (estado='publicado').
# Idempotente. Dry-run por defecto.
# Uso:
#   python scripts\_gen_sintaxis_basico.py           # dry-run
#   python scripts\_gen_sintaxis_basico.py --apply   # aplica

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

CURSO_ID = 14


def mc(enunciado, opciones, correcta, retro, pista):
    return {
        "enunciado": enunciado,
        "opciones": opciones,
        "respuesta_correcta": correcta,
        "retroalimentacion_adaptativa": retro,
        "pista": pista,
    }


MODULOS = [
    # ============ MÓDULO 1: El sintagma ============
    {
        "orden": 1,
        "titulo": "El sintagma",
        "descripcion": "Qué es un sintagma, sintagma nominal y sintagma verbal.",
        "lecciones": [
            {
                "orden": 1, "titulo": "¿Qué es un sintagma?", "tipo": "teoria",
                "contenido": (
                    "<h2>¿Qué es un sintagma?</h2>"
                    "<p>Un <b>sintagma</b> es una palabra o grupo de palabras que funciona como "
                    "una unidad dentro de la oración.</p>"
                    "<p>Tipos según su núcleo:</p>"
                    "<ul>"
                    "<li><b>Nominal (SN)</b>: núcleo sustantivo → «la casa bonita».</li>"
                    "<li><b>Verbal (SV)</b>: núcleo verbo → «come pan».</li>"
                    "<li><b>Preposicional (SPrep)</b>: prep + SN → «en la mesa».</li>"
                    "<li><b>Adjetival (SAdj)</b>: núcleo adjetivo → «muy alto».</li>"
                    "<li><b>Adverbial (SAdv)</b>: núcleo adverbio → «muy lejos».</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Sintagma: definición",
                     mc("¿Qué es un sintagma?",
                        ["una sola palabra", "una palabra o grupo con función unitaria",
                         "un tipo de oración"], "una palabra o grupo con función unitaria",
                        "El sintagma es una unidad dentro de la oración.",
                        "Puede ser una o varias palabras.")),
                    ("SN: 'la casa bonita'",
                     mc("«La casa bonita» es un sintagma…",
                        ["nominal", "verbal", "preposicional"], "nominal",
                        "Su núcleo es 'casa' (sustantivo): sintagma nominal.",
                        "El núcleo es un sustantivo.")),
                    ("SV: 'come pan'",
                     mc("«Come pan» es un sintagma…",
                        ["nominal", "verbal", "adjetival"], "verbal",
                        "Su núcleo es 'come' (verbo): sintagma verbal.",
                        "El núcleo es un verbo.")),
                ],
            },
            {
                "orden": 2, "titulo": "Sintagma nominal (SN)", "tipo": "teoria",
                "contenido": (
                    "<h2>Sintagma nominal (SN)</h2>"
                    "<p>El <b>sintagma nominal</b> tiene como núcleo un <b>sustantivo</b> (o pronombre).</p>"
                    "<p>Estructura típica: (det.) + (adj.) + <b>N</b> + (adj.) + (SPrep).</p>"
                    "<p>Ejemplos: <i>el niño</i>, <i>mi casa grande</i>, <i>la casa de Juan</i>.</p>"
                ),
                "ejercicios": [
                    ("SN: núcleo sustantivo",
                     mc("En «el niño», ¿cuál es el núcleo del SN?",
                        ["el", "niño", "el niño"], "niño",
                        "'Niño' es el sustantivo: núcleo del SN.",
                        "El sustantivo.")),
                    ("SN: 'mi casa grande'",
                     mc("En «mi casa grande», el núcleo es…",
                        ["mi", "casa", "grande"], "casa",
                        "El núcleo es 'casa', un sustantivo.",
                        "El sustantivo.")),
                    ("SN: ¿qué puede ser núcleo?",
                     mc("El núcleo de un SN puede ser…",
                        ["un sustantivo o pronombre", "un verbo", "un adverbio"],
                        "un sustantivo o pronombre",
                        "El SN se centra en un sustantivo o pronombre.",
                        "Sustantivo.")),
                ],
            },
            {
                "orden": 3, "titulo": "Sintagma verbal (SV)", "tipo": "practica",
                "contenido": (
                    "<h2>Sintagma verbal (SV)</h2>"
                    "<p>El <b>sintagma verbal</b> tiene como núcleo un <b>verbo</b>.</p>"
                    "<p>Puede llevar complementos: CD, CI, CC.</p>"
                    "<p>Ejemplos: <i>come pan</i>, <i>vive en Madrid</i>, <i>habla despacio</i>.</p>"
                ),
                "ejercicios": [
                    ("SV: núcleo verbo",
                     mc("En «come pan», ¿cuál es el núcleo del SV?",
                        ["come", "pan", "come pan"], "come",
                        "'Come' es el verbo: núcleo del SV.",
                        "El verbo.")),
                    ("SV: 'vive en Madrid'",
                     mc("En «vive en Madrid», el núcleo es…",
                        ["vive", "en", "Madrid"], "vive",
                        "El núcleo es 'vive', un verbo.",
                        "El verbo.")),
                    ("SV: qué puede ser núcleo",
                     mc("El núcleo del SV siempre es…",
                        ["un sustantivo", "un verbo", "un adverbio"], "un verbo",
                        "El SV tiene siempre un verbo como núcleo.",
                        "Una forma verbal.")),
                ],
            },
        ],
    },
    # ============ MÓDULO 2: El sujeto ============
    {
        "orden": 2,
        "titulo": "El sujeto",
        "descripcion": "Concordancia, sujeto léxico/gramatical y sujeto omitido.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Sujeto y concordancia", "tipo": "teoria",
                "contenido": (
                    "<h2>Sujeto y concordancia</h2>"
                    "<p>El <b>sujeto</b> concuerda con el verbo en <b>número</b> y <b>persona</b>.</p>"
                    "<p>«El niño come» (3.ª sing.) / «Los niños comen» (3.ª plural).</p>"
                    "<p>Si cambia el número del sujeto, cambia el verbo.</p>"
                ),
                "ejercicios": [
                    ("Concordancia: 'el niño come'",
                     mc("En «El niño come», el verbo está en…",
                        ["1.ª sing.", "3.ª sing.", "3.ª plural"], "3.ª sing.",
                        "El sujeto 'el niño' es 3.ª persona singular.",
                        "Singular, tercera persona.")),
                    ("Concordancia: plural",
                     mc("«Los niños ___»: ¿qué forma es correcta?",
                        ["come", "comen", "comemos"], "comen",
                        "El sujeto es plural: el verbo va en plural.",
                        "Coincide en número.")),
                    ("Concordancia: si cambia sujeto",
                     mc("Si el sujeto cambia a plural, el verbo…",
                        ["no cambia", "también cambia a plural", "se vuelve invariable"],
                        "también cambia a plural",
                        "La concordancia exige cambiar el verbo.",
                        "Sujeto y verbo coinciden.")),
                ],
            },
            {
                "orden": 2, "titulo": "Sujeto léxico y gramatical", "tipo": "teoria",
                "contenido": (
                    "<h2>Sujeto léxico y gramatical</h2>"
                    "<p><b>Sujeto léxico</b>: aparece escrito (con palabras). «<i>Juan</i> come».</p>"
                    "<p><b>Sujeto gramatical</b>: se deduce de la desinencia del verbo. «Come» "
                    "(sujeto: él/ella, no escrito).</p>"
                    "<p>En español es muy frecuente el sujeto gramatical (no escrito).</p>"
                ),
                "ejercicios": [
                    ("Sujeto léxico: 'Juan come'",
                     mc("En «Juan come», el sujeto…",
                        ["está escrito", "está omitido", "no existe"], "está escrito",
                        "El sujeto es 'Juan', escrito explícitamente.",
                        "Aparece la palabra.")),
                    ("Sujeto gramatical: 'come'",
                     mc("En «Come pan», el sujeto…",
                        ["está escrito", "está omitido", "no existe"], "está omitido",
                        "El sujeto no está escrito; se deduce de la desinencia.",
                        "No aparece la palabra.")),
                    ("Sujeto gramatical: ¿quién?",
                     mc("«Comemos»: ¿qué sujeto tiene?",
                        ["yo", "nosotros", "ellos"], "nosotros",
                        "La desinencia -mos indica 1.ª persona plural (nosotros).",
                        "1.ª persona plural.")),
                ],
            },
            {
                "orden": 3, "titulo": "Sujeto omitido", "tipo": "practica",
                "contenido": (
                    "<h2>Sujeto omitido</h2>"
                    "<p>En español podemos <b>omitir</b> el sujeto porque el verbo ya nos dice "
                    "la persona.</p>"
                    "<p>«(Yo) canto» / «(Tú) cantas» / «(Él) canta» — la desinencia identifica "
                    "el sujeto.</p>"
                    "<p>Por eso en español es más natural omitirlo si no hay ambigüedad.</p>"
                ),
                "ejercicios": [
                    ("Sujeto omitido: 'cantas'",
                     mc("«Cantas muy bien»: ¿qué sujeto tiene?",
                        ["yo", "tú", "él"], "tú",
                        "La desinencia -as indica 2.ª persona singular (tú).",
                        "Segunda persona.")),
                    ("Sujeto omitido: 'canta'",
                     mc("«Canta en el coro»: ¿qué sujeto tiene?",
                        ["yo", "tú", "él/ella"], "él/ella",
                        "La desinencia -a indica 3.ª persona singular.",
                        "Tercera persona.")),
                    ("Sujeto omitido: ¿cuándo?",
                     mc("¿Cuándo conviene omitir el sujeto en español?",
                        ["cuando no hay ambigüedad", "siempre", "nunca"], "cuando no hay ambigüedad",
                        "Se omite cuando el verbo ya identifica al sujeto.",
                        "Evitar redundancia.")),
                ],
            },
        ],
    },
    # ============ MÓDULO 3: Los complementos del verbo ============
    {
        "orden": 3,
        "titulo": "Los complementos del verbo",
        "descripcion": "Complemento directo, indirecto y circunstancial.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Complemento directo (CD)", "tipo": "teoria",
                "contenido": (
                    "<h2>Complemento directo (CD)</h2>"
                    "<p>El <b>CD</b> recibe directamente la acción del verbo.</p>"
                    "<p>Se reconoce porque:</p>"
                    "<ul>"
                    "<li>Se puede sustituir por <b>lo, la, los, las</b>.</li>"
                    "<li>No lleva preposición (salvo 'a' con personas).</li>"
                    "</ul>"
                    "<p>Ejemplo: «Juan compró <i>un libro</i>» → «Juan <b>lo</b> compró».</p>"
                ),
                "ejercicios": [
                    ("CD: 'compró un libro'",
                     mc("En «Juan compró un libro», el CD es…",
                        ["Juan", "un libro", "compró"], "un libro",
                        "El CD es lo que se compra: 'un libro'.",
                        "Lo comprado.")),
                    ("CD: sustitución",
                     mc("«Juan compró un libro» → ¿cómo se sustituye el CD?",
                        ["Juan lo compró", "Juan la compró", "Juan le compró"], "Juan lo compró",
                        "'Un libro' es masculino singular → 'lo'.",
                        "Masculino singular.")),
                    ("CD: con preposición 'a'",
                     mc("«Vi a María»: ¿qué función tiene 'a María'?",
                        ["CD", "CI", "CC"], "CD",
                        "Con personas, el CD lleva preposición 'a'.",
                        "Es lo que se ve.")),
                ],
            },
            {
                "orden": 2, "titulo": "Complemento indirecto (CI)", "tipo": "teoria",
                "contenido": (
                    "<h2>Complemento indirecto (CI)</h2>"
                    "<p>El <b>CI</b> recibe el beneficio o daño de la acción. Responde a "
                    "«¿a quién?» / «¿para quién?».</p>"
                    "<p>Se puede sustituir por <b>le, les</b>.</p>"
                    "<p>Ejemplo: «Juan dio <i>un libro a María</i>» → «Juan <b>le</b> dio un libro».</p>"
                ),
                "ejercicios": [
                    ("CI: 'dio a María'",
                     mc("En «Juan dio un libro a María», el CI es…",
                        ["Juan", "un libro", "a María"], "a María",
                        "El CI es 'a María' (quien recibe).",
                        "Quien recibe.")),
                    ("CI: sustitución",
                     mc("«Juan dio un libro a María» → ¿cómo se sustituye el CI?",
                        ["Juan le dio un libro", "Juan lo dio un libro",
                         "Juan la dio un libro"], "Juan le dio un libro",
                        "El CI se sustituye por 'le'.",
                        "Le/les.")),
                    ("CI: pregunta clave",
                     mc("El CI responde a la pregunta…",
                        ["¿qué?", "¿a quién?", "¿cuándo?"], "¿a quién?",
                        "El CI responde a '¿a quién?' o '¿para quién?'.",
                        "Beneficiario.")),
                ],
            },
            {
                "orden": 3, "titulo": "Complemento circunstancial (CC)", "tipo": "practica",
                "contenido": (
                    "<h2>Complemento circunstancial (CC)</h2>"
                    "<p>El <b>CC</b> indica las circunstancias de la acción: tiempo, lugar, modo, "
                    "causa, cantidad...</p>"
                    "<p>Tipos:</p>"
                    "<ul>"
                    "<li><b>Tiempo</b>: «Llegó <i>ayer</i>».</li>"
                    "<li><b>Lugar</b>: «Vive <i>en Madrid</i>».</li>"
                    "<li><b>Modo</b>: «Habla <i>despacio</i>».</li>"
                    "<li><b>Causa</b>: «Lloró <i>por la película</i>».</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("CC tiempo",
                     mc("En «Llegó ayer», 'ayer' es CC de…",
                        ["tiempo", "lugar", "modo"], "tiempo",
                        "'Ayer' indica cuándo: CC de tiempo.",
                        "Indica cuándo.")),
                    ("CC lugar",
                     mc("En «Vive en Madrid», 'en Madrid' es CC de…",
                        ["tiempo", "lugar", "modo"], "lugar",
                        "'En Madrid' indica dónde: CC de lugar.",
                        "Indica dónde.")),
                    ("CC modo",
                     mc("En «Habla despacio», 'despacio' es CC de…",
                        ["tiempo", "lugar", "modo"], "modo",
                        "'Despacio' indica cómo: CC de modo.",
                        "Indica cómo.")),
                ],
            },
        ],
    },
    # ============ MÓDULO 4: Tipos de oración (sintaxis) ============
    {
        "orden": 4,
        "titulo": "Tipos de oración (sintaxis)",
        "descripcion": "Simple vs compuesta, coordinadas y subordinadas.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Oración simple vs compuesta", "tipo": "teoria",
                "contenido": (
                    "<h2>Oración simple vs compuesta</h2>"
                    "<p><b>Simple</b>: un solo verbo (o perífrasis). «Juan come pan».</p>"
                    "<p><b>Compuesta</b>: dos o más verbos. «Juan come y María bebe».</p>"
                    "<p>Las compuestas se dividen en <b>coordinadas</b> y <b>subordinadas</b>.</p>"
                ),
                "ejercicios": [
                    ("Simple: un verbo",
                     mc("«Juan come pan» es una oración…",
                        ["simple", "compuesta", "impersonal"], "simple",
                        "Tiene un solo verbo: es simple.",
                        "Un verbo.")),
                    ("Compuesta: dos verbos",
                     mc("«Juan come y María bebe» es una oración…",
                        ["simple", "compuesta", "impersonal"], "compuesta",
                        "Tiene dos verbos ('come', 'bebe'): compuesta.",
                        "Dos verbos.")),
                    ("Simple: definición",
                     mc("Una oración simple tiene…",
                        ["un solo verbo", "dos verbos", "ningún verbo"], "un solo verbo",
                        "La oración simple tiene un verbo.",
                        "Un predicado.")),
                ],
            },
            {
                "orden": 2, "titulo": "Oraciones coordinadas", "tipo": "teoria",
                "contenido": (
                    "<h2>Oraciones coordinadas</h2>"
                    "<p>Dos oraciones se unen en pie de igualdad mediante un <b>nexo</b>:</p>"
                    "<ul>"
                    "<li><b>Copulativas</b> (y, e): «Juan come <i>y</i> María bebe».</li>"
                    "<li><b>Adversativas</b> (pero, sino): «Quería ir, <i>pero</i> llovía».</li>"
                    "<li><b>Disyuntivas</b> (o, u): «¿Vienes <i>o</i> te quedas?».</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Coordinada copulativa",
                     mc("«Juan come y María bebe» es coordinada…",
                        ["copulativa", "adversativa", "disyuntiva"], "copulativa",
                        "El nexo 'y' es copulativo (suma).",
                        "Nexo 'y'.")),
                    ("Coordinada adversativa",
                     mc("«Quería ir, pero llovía» es coordinada…",
                        ["copulativa", "adversativa", "disyuntiva"], "adversativa",
                        "El nexo 'pero' es adversativo (oposición).",
                        "Nexo 'pero'.")),
                    ("Coordinada disyuntiva",
                     mc("«¿Vienes o te quedas?» es coordinada…",
                        ["copulativa", "adversativa", "disyuntiva"], "disyuntiva",
                        "El nexo 'o' es disyuntivo (alternativa).",
                        "Nexo 'o'.")),
                ],
            },
            {
                "orden": 3, "titulo": "Oraciones subordinadas", "tipo": "practica",
                "contenido": (
                    "<h2>Oraciones subordinadas</h2>"
                    "<p>Una oración <b>subordinada</b> depende de otra (la principal) y cumple "
                    "una función dentro de ella.</p>"
                    "<p>Tipos básicos:</p>"
                    "<ul>"
                    "<li><b>Sustantivas</b>: funcionan como SN. «Me gusta <i>que vengas</i>».</li>"
                    "<li><b>Adjetivas</b> (relativas): modifican a un sustantivo. «El libro "
                    "<i>que leí</i>».</li>"
                    "<li><b>Adverbiales</b>: funcionan como CC. «Vine <i>cuando me llamaste</i>».</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Subordinada sustantiva",
                     mc("«Me gusta que vengas»: la subordinada 'que vengas' es…",
                        ["sustantiva", "adjetiva", "adverbial"], "sustantiva",
                        "Funciona como sujeto (sustantiva).",
                        "Funciona como SN.")),
                    ("Subordinada adjetiva",
                     mc("«El libro que leí»: 'que leí' es subordinada…",
                        ["sustantiva", "adjetiva", "adverbial"], "adjetiva",
                        "Modifica al sustantivo 'libro' (adjetiva/relativa).",
                        "Modifica a un sustantivo.")),
                    ("Subordinada adverbial",
                     mc("«Vine cuando me llamaste»: 'cuando me llamaste' es subordinada…",
                        ["sustantiva", "adjetiva", "adverbial"], "adverbial",
                        "Funciona como CC de tiempo (adverbial).",
                        "Indica cuándo.")),
                ],
            },
        ],
    },
]


PREGUNTAS_FINALES = [
    ("¿Qué es un sintagma?",
     ["una sola palabra", "una palabra o grupo con función unitaria", "un tipo de oración"],
     "una palabra o grupo con función unitaria"),
    ("«La casa bonita» es un sintagma…",
     ["nominal", "verbal", "preposicional"], "nominal"),
    ("El núcleo del SV siempre es…",
     ["un sustantivo", "un verbo", "un adverbio"], "un verbo"),
    ("Si el sujeto cambia a plural, el verbo…",
     ["no cambia", "también cambia a plural", "se vuelve invariable"],
     "también cambia a plural"),
    ("En «Come pan», el sujeto…",
     ["está escrito", "está omitido", "no existe"], "está omitido"),
    ("En «Juan compró un libro», el CD es…",
     ["Juan", "un libro", "compró"], "un libro"),
    ("El CI se puede sustituir por…",
     ["lo/la/los/las", "le/les", "me/te"], "le/les"),
    ("En «Llegó ayer», 'ayer' es CC de…",
     ["tiempo", "lugar", "modo"], "tiempo"),
    ("Una oración simple tiene…",
     ["un solo verbo", "dos verbos", "ningún verbo"], "un solo verbo"),
    ("«Quería ir, pero llovía» es coordinada…",
     ["copulativa", "adversativa", "disyuntiva"], "adversativa"),
]


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== REWRITE SINTAXIS  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

    curso = Curso.objects.filter(id=CURSO_ID).first()
    if not curso:
        print(f"[ERROR] Curso id={CURSO_ID} no existe")
        return
    print(f"Curso: id={curso.id} '{curso.titulo}' (estado={curso.estado})\n")

    stats = {"m2m_cleared": 0, "lec_cleaned": 0, "mod_ok": 0, "lec_ok": 0,
             "ej_ok": 0, "m2m_add": 0, "eval_deleted": 0, "eval_ok": 0, "preg_ok": 0,
             "publicado": 0}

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
                titulo="Evaluación final — Sintaxis Básica",
                defaults={
                    "descripcion": "Evaluación final del curso Sintaxis Básica (A1).",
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
            print(f"   duracion_estimada: {curso.duracion_estimada} → {horas} h")
            print(f"   puntos_totales:    {curso.puntos_totales} → {total_pts}")
            curso.duracion_estimada = horas
            curso.puntos_totales = total_pts

            # Publicar el curso (está en borrador)
            if curso.estado != "publicado":
                print(f"   estado: {curso.estado} → 'publicado'")
                curso.estado = "publicado"
                stats["publicado"] = 1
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
    print(f"  Curso publicado:             {stats['publicado']}")
    if not aplicar:
        print("\n[DRY-RUN] Transacción revertida. Ejecuta con --apply para persistir.")


if __name__ == "__main__":
    run()