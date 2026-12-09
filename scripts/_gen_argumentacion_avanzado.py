# scripts/_gen_argumentacion_avanzado.py
# Reescribe Course 24 "Argumentación" con contenido real (argumento, tipos, falacias, estructura).
# Idempotente. Dry-run por defecto.
# Uso:
#   python scripts\_gen_argumentacion_avanzado.py           # dry-run
#   python scripts\_gen_argumentacion_avanzado.py --apply   # aplica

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

CURSO_ID = 24


def mc(enunciado, opciones, correcta, retro, pista):
    return {
        "enunciado": enunciado,
        "opciones": opciones,
        "respuesta_correcta": correcta,
        "retroalimentacion_adaptativa": retro,
        "pista": pista,
    }


MODULOS = [
    # ============ MÓDULO 1: El argumento ============
    {
        "orden": 1,
        "titulo": "El argumento",
        "descripcion": "Qué es argumentar, premisa/conclusión, validez.",
        "lecciones": [
            {
                "orden": 1, "titulo": "¿Qué es argumentar?", "tipo": "teoria",
                "contenido": (
                    "<h2>¿Qué es argumentar?</h2>"
                    "<p><b>Argumentar</b> es dar razones para defender una idea o para refutar otra.</p>"
                    "<p>No es lo mismo que <b>opinar</b>: opinar es decir lo que piensas; argumentar es "
                    "justificar con razones.</p>"
                    "<p>Un argumento tiene: <b>premisas</b> (razones) + <b>conclusión</b> (lo que se "
                    "defiende).</p>"
                ),
                "ejercicios": [
                    ("Argumentación: qué es",
                     mc("¿Qué es argumentar?",
                        ["decir lo que piensas", "dar razones para defender una idea",
                         "repetir una opinión"], "dar razones para defender una idea",
                        "Argumentar es dar razones para defender una idea.",
                        "Justificar con razones.")),
                    ("Argumentación: argumento",
                     mc("Un argumento tiene…",
                        ["solo conclusión", "premisas + conclusión", "solo premisas"],
                        "premisas + conclusión",
                        "El argumento une premisas (razones) y conclusión.",
                        "Razones + idea.")),
                    ("Argumentación: opinar vs argumentar",
                     mc("Opinar es distinto de argumentar porque opinar…",
                        ["da razones", "no necesariamente da razones", "es más lento"],
                        "no necesariamente da razones",
                        "Opinar no exige justificación.",
                        "Sin razones.")),
                ],
            },
            {
                "orden": 2, "titulo": "Premisa y conclusión", "tipo": "teoria",
                "contenido": (
                    "<h2>Premisa y conclusión</h2>"
                    "<p><b>Premisa</b>: afirmación que se ofrece como razón. Suele ir introducida por "
                    "«porque», «ya que», «puesto que».</p>"
                    "<p><b>Conclusión</b>: afirmación que se defiende. Suele ir introducida por «por lo "
                    "tanto», «en consecuencia», «así que».</p>"
                    "<p>Ejemplo: «Llueve (premisa), así que cogeré el paraguas (conclusión)».</p>"
                ),
                "ejercicios": [
                    ("Argumentación: premisa",
                     mc("La premisa de un argumento es…",
                        ["la conclusión", "la razón que se ofrece", "el título"],
                        "la razón que se ofrece",
                        "La premisa es la razón.",
                        "Lo que justifica.")),
                    ("Argumentación: conclusión",
                     mc("La conclusión es…",
                        ["la razón", "lo que se defiende", "el ejemplo"],
                        "lo que se defiende",
                        "La conclusión es lo que se defiende.",
                        "La idea final.")),
                    ("Argumentación: 'Llueve, así que…'",
                     mc("En «Llueve, así que cogeré el paraguas», la premisa es…",
                        ["llueve", "cogeré el paraguas", "el paraguas"], "llueve",
                        "'Llueve' es la premisa; el paraguas es la conclusión.",
                        "Lo primero.")),
                ],
            },
            {
                "orden": 3, "titulo": "Argumentos válidos e inválidos", "tipo": "practica",
                "contenido": (
                    "<h2>Argumentos válidos e inválidos</h2>"
                    "<p>Un argumento es <b>válido</b> si, cuando las premisas son verdaderas, la "
                    "conclusión también lo es necesariamente.</p>"
                    "<p>Un argumento es <b>inválido</b> si la conclusión no se sigue de las premisas.</p>"
                    "<p>Válido: «Todos los hombres son mortales. Sócrates es hombre. → Sócrates es "
                    "mortal».</p>"
                    "<p>Inválido: «Los gatos maúllan. Mi perro maúlla. → Mi perro es un gato».</p>"
                ),
                "ejercicios": [
                    ("Argumentación: válido",
                     mc("Un argumento válido…",
                        ["siempre es verdadero", "la conclusión se sigue de las premisas",
                         "es el más largo"], "la conclusión se sigue de las premisas",
                        "En un argumento válido la conclusión se sigue de las premisas.",
                        "La conclusión depende.")),
                    ("Argumentación: Sócrates",
                     mc("«Todos los hombres son mortales. Sócrates es hombre. → Sócrates es mortal» es…",
                        ["válido", "inválido", "indeterminado"], "válido",
                        "La conclusión se sigue necesariamente.",
                        "Silogismo clásico.")),
                    ("Argumentación: inválido",
                     mc("«Los gatos maúllan. Mi perro maúlla. → Mi perro es un gato» es…",
                        ["válido", "inválido", "indeterminado"], "inválido",
                        "Que un perro maúlle no lo convierte en gato.",
                        "La conclusión no se sigue.")),
                ],
            },
        ],
    },
    # ============ MÓDULO 2: Tipos de argumentos ============
    {
        "orden": 2,
        "titulo": "Tipos de argumentos",
        "descripcion": "Lógicos, por analogía y de autoridad.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Argumentos lógicos", "tipo": "teoria",
                "contenido": (
                    "<h2>Argumentos lógicos</h2>"
                    "<p>Los <b>argumentos lógicos</b> se basan en la deducción: si las premisas son "
                    "verdaderas, la conclusión es verdadera.</p>"
                    "<p>Estructura clásica (silogismo):</p>"
                    "<ul><li>Premisa mayor: Todos los A son B.</li>"
                    "<li>Premisa menor: X es A.</li>"
                    "<li>Conclusión: X es B.</li></ul>"
                ),
                "ejercicios": [
                    ("Argumentación: lógico",
                     mc("Los argumentos lógicos se basan en…",
                        ["la emoción", "la deducción", "la autoridad"], "la deducción",
                        "El argumento lógico deduce.",
                        "Razonamiento.")),
                    ("Argumentación: silogismo",
                     mc("Un silogismo tiene…",
                        ["una premisa", "dos premisas y una conclusión", "solo conclusión"],
                        "dos premisas y una conclusión",
                        "Premisa mayor + menor + conclusión.",
                        "Dos y una.")),
                    ("Argumentación: ejemplo silogismo",
                     mc("«Todos los A son B. X es A. → X es B» es un…",
                        ["silogismo", "argumento por analogía", "falacia"], "silogismo",
                        "Estructura clásica del silogismo.",
                        "Forma deductiva.")),
                ],
            },
            {
                "orden": 2, "titulo": "Argumentos por analogía", "tipo": "teoria",
                "contenido": (
                    "<h2>Argumentos por analogía</h2>"
                    "<p>Los <b>argumentos por analogía</b> comparan dos casos: si se parecen en lo "
                    "conocido, probablemente se parezcan en lo desconocido.</p>"
                    "<p>Ejemplo: «Este coche y aquel son del mismo modelo y año; si aquel funciona "
                    "bien, este también».</p>"
                    "<p>La analogía no prueba, pero sugiere.</p>"
                ),
                "ejercicios": [
                    ("Argumentación: analogía",
                     mc("Un argumento por analogía…",
                        ["deduce necesariamente", "compara dos casos", "cita a un experto"],
                        "compara dos casos",
                        "La analogía compara.",
                        "Dos casos parecidos.")),
                    ("Argumentación: analogía fuerza",
                     mc("La analogía…",
                        ["prueba al 100%", "sugiere, no prueba", "es falacia siempre"],
                        "sugiere, no prueba",
                        "La analogía sugiere, no demuestra.",
                        "No es prueba definitiva.")),
                    ("Argumentación: ejemplo analogía",
                     mc("«Este coche y aquel son del mismo modelo; si aquel funciona, este también» es un argumento…",
                        ["lógico", "por analogía", "de autoridad"], "por analogía",
                        "Compara dos coches del mismo modelo.",
                        "Mismo modelo.")),
                ],
            },
            {
                "orden": 3, "titulo": "Argumentos de autoridad", "tipo": "practica",
                "contenido": (
                    "<h2>Argumentos de autoridad</h2>"
                    "<p>Los <b>argumentos de autoridad</b> se apoyan en la opinión de un experto o "
                    "fuente reconocida.</p>"
                    "<p>Son válidos si la autoridad es <b>experta en el tema</b> y <b>no tiene conflicto "
                    "de interés</b>.</p>"
                    "<p>Ejemplo: «Según la OMS, el tabaco es dañino».</p>"
                ),
                "ejercicios": [
                    ("Argumentación: autoridad",
                     mc("Un argumento de autoridad se apoya en…",
                        ["la emoción", "un experto o fuente", "la analogía"],
                        "un experto o fuente",
                        "Se apoya en un experto.",
                        "Fuente reconocida.")),
                    ("Argumentación: autoridad válida",
                     mc("Un argumento de autoridad es válido si…",
                        ["es famoso", "el experto es del tema y sin conflicto", "dice lo que quiero"],
                        "el experto es del tema y sin conflicto",
                        "Debe ser experto y sin conflicto de interés.",
                        "Experto en el tema.")),
                    ("Argumentación: OMS",
                     mc("«Según la OMS, el tabaco es dañino» es un argumento…",
                        ["lógico", "por analogía", "de autoridad"], "de autoridad",
                        "Cita una fuente experta (OMS).",
                        "Fuente oficial.")),
                ],
            },
        ],
    },
    # ============ MÓDULO 3: Falacias ============
    {
        "orden": 3,
        "titulo": "Falacias",
        "descripcion": "Qué es una falacia, tipos comunes y cómo detectarlas.",
        "lecciones": [
            {
                "orden": 1, "titulo": "¿Qué es una falacia?", "tipo": "teoria",
                "contenido": (
                    "<h2>¿Qué es una falacia?</h2>"
                    "<p>Una <b>falacia</b> es un argumento que <b>parece válido pero no lo es</b>.</p>"
                    "<p>Hay dos tipos:</p>"
                    "<ul>"
                    "<li><b>Formales</b>: el error está en la estructura lógica.</li>"
                    "<li><b>Informales</b>: el error está en el contenido o en la retórica.</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Argumentación: falacia",
                     mc("Una falacia es un argumento que…",
                        ["es siempre falso", "parece válido pero no lo es", "es el más largo"],
                        "parece válido pero no lo es",
                        "Parece válido, pero no lo es.",
                        "Engaña.")),
                    ("Argumentación: falacias formales",
                     mc("Las falacias formales tienen el error en…",
                        ["la estructura lógica", "el contenido", "la ortografía"],
                        "la estructura lógica",
                        "Error en la forma lógica.",
                        "En la forma.")),
                    ("Argumentación: falacias informales",
                     mc("Las falacias informales tienen el error en…",
                        ["la estructura", "el contenido o la retórica", "la puntuación"],
                        "el contenido o la retórica",
                        "Error en el contenido o retórica.",
                        "En el contenido.")),
                ],
            },
            {
                "orden": 2, "titulo": "Falacias informales comunes", "tipo": "teoria",
                "contenido": (
                    "<h2>Falacias informales comunes</h2>"
                    "<ul>"
                    "<li><b>Ad hominem</b>: atacar a la persona, no al argumento.</li>"
                    "<li><b>Hombre de paja</b>: distorsionar el argumento del otro.</li>"
                    "<li><b>Apelación a la emoción</b>: manipular con miedo o lástima.</li>"
                    "<li><b>Falso dilema</b>: presentar solo dos opciones cuando hay más.</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Argumentación: ad hominem",
                     mc("«No le hagas caso, es un mentiroso» es una falacia…",
                        ["ad hominem", "hombre de paja", "falso dilema"], "ad hominem",
                        "Ataca a la persona, no al argumento.",
                        "Ataque personal.")),
                    ("Argumentación: falso dilema",
                     mc("«O estás conmigo o estás contra mí» es una falacia…",
                        ["ad hominem", "hombre de paja", "falso dilema"], "falso dilema",
                        "Presenta solo dos opciones.",
                        "Solo dos opciones.")),
                    ("Argumentación: apelación a emoción",
                     mc("«Piensa en los niños pobres» para defender una idea es una falacia de…",
                        ["ad hominem", "apelación a la emoción", "autoridad"], "apelación a la emoción",
                        "Usa la emoción para convencer.",
                        "Juega con sentimientos.")),
                ],
            },
            {
                "orden": 3, "titulo": "Cómo detectar falacias", "tipo": "practica",
                "contenido": (
                    "<h2>Cómo detectar falacias</h2>"
                    "<p>Preguntas para detectar falacias:</p>"
                    "<ul>"
                    "<li>¿Se ataca a la persona o al argumento?</li>"
                    "<li>¿Se distorsiona lo que dijo el otro?</li>"
                    "<li>¿Se apela a la emoción en lugar de a razones?</li>"
                    "<li>¿Hay solo dos opciones o hay más?</li>"
                    "<li>¿La autoridad citada es experta en el tema?</li>"
                    "</ul>"
                ),
                "ejercicios": [
                    ("Argumentación: detectar 1",
                     mc("«Eres muy joven para opinar sobre economía» es una falacia…",
                        ["ad hominem", "falso dilema", "autoridad"], "ad hominem",
                        "Ataca a la persona (juventud), no al argumento.",
                        "Ataque personal.")),
                    ("Argumentación: detectar 2",
                     mc("«Si no compras esto, tu familia sufrirá» es una falacia de…",
                        ["ad hominem", "apelación a la emoción", "hombre de paja"],
                        "apelación a la emoción",
                        "Manipula con el miedo.",
                        "Juega con la culpa.")),
                    ("Argumentación: detectar 3",
                     mc("«Todos lo hacen, así que está bien» es una falacia…",
                        ["ad populum", "ad hominem", "falso dilema"], "ad populum",
                        "Apela a la mayoría (ad populum).",
                        "Lo hace todo el mundo.")),
                ],
            },
        ],
    },
    # ============ MÓDULO 4: Estructura argumentativa ============
    {
        "orden": 4,
        "titulo": "Estructura argumentativa",
        "descripcion": "Tesis, argumentos, contraargumentación y conclusión.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Tesis y argumentos", "tipo": "teoria",
                "contenido": (
                    "<h2>Tesis y argumentos</h2>"
                    "<p>La <b>tesis</b> es la idea que se defiende. Debe ser:</p>"
                    "<ul>"
                    "<li>Clara (una sola idea).</li>"
                    "<li>Discutible (no obvia).</li>"
                    "<li>Defendible con argumentos.</li>"
                    "</ul>"
                    "<p>Los <b>argumentos</b> son las razones que la sostienen.</p>"
                ),
                "ejercicios": [
                    ("Argumentación: tesis",
                     mc("La tesis de un texto argumentativo es…",
                        ["un ejemplo", "la idea que se defiende", "la conclusión final"],
                        "la idea que se defiende",
                        "La tesis es la idea que se defiende.",
                        "La idea central.")),
                    ("Argumentación: tesis clara",
                     mc("Una tesis debe ser…",
                        ["larga y compleja", "clara y discutible", "obvia"],
                        "clara y discutible",
                        "Clara y discutible.",
                        "Una sola idea.")),
                    ("Argumentación: argumentos",
                     mc("Los argumentos son…",
                        ["ejemplos", "las razones que sostienen la tesis", "las conclusiones"],
                        "las razones que sostienen la tesis",
                        "Las razones que sostienen la tesis.",
                        "Justifican.")),
                ],
            },
            {
                "orden": 2, "titulo": "Contraargumentación", "tipo": "teoria",
                "contenido": (
                    "<h2>Contraargumentación</h2>"
                    "<p><b>Contraargumentar</b> es anticipar y responder a las objeciones que podría "
                    "hacer el oponente.</p>"
                    "<p>Fortalece el argumento porque demuestra que has considerado otras posturas.</p>"
                    "<p>Estructura: «Alguien podría decir que X, pero…».</p>"
                ),
                "ejercicios": [
                    ("Argumentación: contraargumentar",
                     mc("Contraargumentar es…",
                        ["atacar al oponente", "anticipar y responder objeciones",
                         "repetir la tesis"], "anticipar y responder objeciones",
                        "Anticipar y responder objeciones.",
                        "Fortalecer el argumento.")),
                    ("Argumentación: contraargumento",
                     mc("Un buen contraargumento…",
                        ["ignora al oponente", "responde a la objeción", "cambia de tema"],
                        "responde a la objeción",
                        "Responde a la objeción.",
                        "Considera al oponente.")),
                    ("Argumentación: estructura",
                     mc("«Alguien podría decir que X, pero…» introduce…",
                        ["un ejemplo", "una contraargumentación", "una cita"], "una contraargumentación",
                        "Introduce la contraargumentación.",
                        "Anticipa la objeción.")),
                ],
            },
            {
                "orden": 3, "titulo": "Conclusión argumentativa", "tipo": "practica",
                "contenido": (
                    "<h2>Conclusión argumentativa</h2>"
                    "<p>La conclusión de un texto argumentativo:</p>"
                    "<ul>"
                    "<li>Retoma la tesis.</li>"
                    "<li>Resume los argumentos principales.</li>"
                    "<li>No introduce ideas nuevas.</li>"
                    "</ul>"
                    "<p>Debe cerrar con fuerza: es lo último que el lector recuerda.</p>"
                ),
                "ejercicios": [
                    ("Argumentación: conclusión",
                     mc("La conclusión argumentativa…",
                        ["introduce nuevas ideas", "retoma la tesis y resume", "alarga el texto"],
                        "retoma la tesis y resume",
                        "Retoma la tesis y resume.",
                        "Cierre.")),
                    ("Argumentación: qué NO",
                     mc("¿Qué NO debe hacer una conclusión?",
                        ["resumir", "introducir ideas nuevas", "retomar la tesis"],
                        "introducir ideas nuevas",
                        "No introduce ideas nuevas.",
                        "Nada nuevo.")),
                    ("Argumentación: cierre",
                     mc("La conclusión debe…",
                        ["ser neutra", "cerrar con fuerza", "repetir palabra por palabra"],
                        "cerrar con fuerza",
                        "Debe cerrar con fuerza.",
                        "Lo último que queda.")),
                ],
            },
        ],
    },
]


PREGUNTAS_FINALES = [
    ("¿Qué es argumentar?",
     ["decir lo que piensas", "dar razones para defender una idea", "repetir una opinión"],
     "dar razones para defender una idea"),
    ("Un argumento tiene…",
     ["solo conclusión", "premisas + conclusión", "solo premisas"], "premisas + conclusión"),
    ("La premisa de un argumento es…",
     ["la conclusión", "la razón que se ofrece", "el título"], "la razón que se ofrece"),
    ("Un argumento válido…",
     ["siempre es verdadero", "la conclusión se sigue de las premisas", "es el más largo"],
     "la conclusión se sigue de las premisas"),
    ("Los argumentos lógicos se basan en…",
     ["la emoción", "la deducción", "la autoridad"], "la deducción"),
    ("Un argumento por analogía…",
     ["deduce necesariamente", "compara dos casos", "cita a un experto"], "compara dos casos"),
    ("Un argumento de autoridad es válido si…",
     ["es famoso", "el experto es del tema y sin conflicto", "dice lo que quiero"],
     "el experto es del tema y sin conflicto"),
    ("Una falacia es un argumento que…",
     ["es siempre falso", "parece válido pero no lo es", "es el más largo"],
     "parece válido pero no lo es"),
    ("«No le hagas caso, es un mentiroso» es una falacia…",
     ["ad hominem", "hombre de paja", "falso dilema"], "ad hominem"),
    ("«O estás conmigo o estás contra mí» es una falacia…",
     ["ad hominem", "hombre de paja", "falso dilema"], "falso dilema"),
]


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== REWRITE ARGUMENTACIÓN  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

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
                titulo="Evaluación final — Argumentación",
                defaults={
                    "descripcion": "Evaluación final del curso Argumentación.",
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
            if curso.estado != "publicado":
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