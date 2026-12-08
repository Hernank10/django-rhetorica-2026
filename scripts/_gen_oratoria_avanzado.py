# scripts/_gen_oratoria_avanzado.py
# Reescribe Course 23 "Oratoria" con contenido real (voz, cuerpo, estructura, tipos de discurso).
# Idempotente. Dry-run por defecto.
# Uso:
#   python scripts\_gen_oratoria_avanzado.py           # dry-run
#   python scripts\_gen_oratoria_avanzado.py --apply   # aplica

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

CURSO_ID = 23


def mc(enunciado, opciones, correcta, retro, pista):
    return {
        "enunciado": enunciado,
        "opciones": opciones,
        "respuesta_correcta": correcta,
        "retroalimentacion_adaptativa": retro,
        "pista": pista,
    }


MODULOS = [
    # ============ MÓDULO 1: La voz ============
    {
        "orden": 1,
        "titulo": "La voz",
        "descripcion": "Proyección, entonación, ritmo y pausas.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Proyección y volumen", "tipo": "teoria",
                "contenido": (
                    "<h2>Proyección y volumen</h2>"
                    "<p><b>Proyectar la voz</b> no es gritar: es usar la respiración diafragmática "
                    "para que la voz llegue al fondo de la sala sin esfuerzo.</p>"
                    "<p>Claves:</p>"
                    "<ul><li>Respirar por el diafragma.</li>"
                    "<li>Apoyar la voz en el aire.</li>"
                    "<li>Adaptar el volumen al espacio.</li></ul>"
                ),
                "ejercicios": [
                    ("Oratoria: ¿qué es proyectar?",
                     mc("Proyectar la voz significa…",
                        ["gritar todo el tiempo", "usar la respiración para llegar al fondo",
                         "hablar muy bajo"], "usar la respiración para llegar al fondo",
                        "Proyectar es llegar al fondo sin gritar.",
                        "Es técnica, no fuerza.")),
                    ("Oratoria: cuándo subir volumen",
                     mc("¿Cuándo hay que subir el volumen?",
                        ["siempre", "en espacios grandes o con ruido", "nunca"],
                        "en espacios grandes o con ruido",
                        "El volumen se adapta al espacio.",
                        "Depende del lugar.")),
                    ("Oratoria: qué NO hacer",
                     mc("¿Qué NO se debe hacer al hablar en público?",
                        ["respirar bien", "gritar sin control", "modular la voz"],
                        "gritar sin control",
                        "Gritar cansa y no es proyectar.",
                        "Forzar la voz daña.")),
                ],
            },
            {
                "orden": 2, "titulo": "Entonación", "tipo": "teoria",
                "contenido": (
                    "<h2>Entonación</h2>"
                    "<p>La <b>entonación</b> es la variación del tono de voz. Da sentido y "
                    "evita la monotonía.</p>"
                    "<p>Ejemplos:</p>"
                    "<ul><li><b>Ascendente</b>: preguntas («¿Vienes?»).</li>"
                    "<li><b>Descendente</b>: afirmaciones («Vengo»).</li></ul>"
                ),
                "ejercicios": [
                    ("Oratoria: entonación definición",
                     mc("La entonación es…",
                        ["el volumen", "la variación del tono", "la velocidad"],
                        "la variación del tono",
                        "La entonación varía el tono de la voz.",
                        "Sube y baja el tono.")),
                    ("Oratoria: pregunta ascendente",
                     mc("En castellano, las preguntas suelen tener entonación…",
                        ["ascendente", "descendente", "plana"], "ascendente",
                        "Las preguntas suben al final.",
                        "Sube al final.")),
                    ("Oratoria: monotonía",
                     mc("La monotonía en el discurso provoca…",
                        ["interés", "aburrimiento", "risa"], "aburrimiento",
                        "La falta de variación aburre.",
                        "No cambia el tono.")),
                ],
            },
            {
                "orden": 3, "titulo": "Ritmo y pausas", "tipo": "practica",
                "contenido": (
                    "<h2>Ritmo y pausas</h2>"
                    "<p>El <b>ritmo</b> es la velocidad y cadencia del discurso. Las <b>pausas</b> "
                    "sirven para:</p>"
                    "<ul><li>Respirar.</li>"
                    "<li>Dar énfasis a una idea.</li>"
                    "<li>Permitir que el público procese.</li></ul>"
                    "<p>Una pausa bien colocada vale más que una palabra de más.</p>"
                ),
                "ejercicios": [
                    ("Oratoria: pausas función",
                     mc("¿Para qué sirven las pausas en un discurso?",
                        ["para rellenar", "para dar énfasis y respirar", "para acelerar"],
                        "para dar énfasis y respirar",
                        "Las pausas dan énfasis y permiten respirar.",
                        "Son pausas activas.")),
                    ("Oratoria: ritmo definición",
                     mc("El ritmo del discurso es…",
                        ["el volumen", "la velocidad y cadencia", "la entonación"],
                        "la velocidad y cadencia",
                        "El ritmo es velocidad + cadencia.",
                        "Cómo de rápido hablas.")),
                    ("Oratoria: pausa larga",
                     mc("Una pausa demasiado larga puede…",
                        ["dar énfasis", "crear incomodidad", "mejorar el discurso"],
                        "crear incomodidad",
                        "Pausas muy largas incomodan.",
                        "Demasiado silencio.")),
                ],
            },
        ],
    },
    # ============ MÓDULO 2: El cuerpo ============
    {
        "orden": 2,
        "titulo": "El cuerpo",
        "descripcion": "Postura, gestos, contacto visual y lenguaje corporal.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Postura y gestos", "tipo": "teoria",
                "contenido": (
                    "<h2>Postura y gestos</h2>"
                    "<p>La <b>postura</b> debe ser erguida y natural: pies firmes, hombros relajados, "
                    "espalda recta.</p>"
                    "<p>Los <b>gestos</b> acompañan al mensaje. Deben ser:</p>"
                    "<ul><li>Naturales, no ensayados en exceso.</li>"
                    "<li>Coherentes con lo que dices.</li>"
                    "<li>Visibles pero no exagerados.</li></ul>"
                ),
                "ejercicios": [
                    ("Oratoria: postura",
                     mc("La postura correcta al hablar en público es…",
                        ["erguida y natural", "encorvada", "rígida como una estatua"],
                        "erguida y natural",
                        "Postura erguida y natural.",
                        "Firme pero no rígida.")),
                    ("Oratoria: gestos",
                     mc("Los gestos deben ser…",
                        ["exagerados", "naturales y coherentes", "nulos"],
                        "naturales y coherentes",
                        "Los gestos acompañan el mensaje con naturalidad.",
                        "Ni exagerados ni ausentes.")),
                    ("Oratoria: gestos nerviosos",
                     mc("Los gestos nerviosos (tocarse el pelo, mover las manos sin control)…",
                        ["ayudan", "distraen al público", "no importan"], "distraen al público",
                        "Los tics nerviosos distraen.",
                        "Llaman la atención.")),
                ],
            },
            {
                "orden": 2, "titulo": "Contacto visual", "tipo": "teoria",
                "contenido": (
                    "<h2>Contacto visual</h2>"
                    "<p>Mirar al público <b>conecta</b>: transmite seguridad y hace que el oyente se "
                    "sienta interpelado.</p>"
                    "<p>Técnica: barrer la sala con la mirada, 3-5 segundos por persona. No fijarse "
                    "solo en una persona ni mirar al suelo.</p>"
                ),
                "ejercicios": [
                    ("Oratoria: contacto visual",
                     mc("El contacto visual con el público…",
                        ["intimida", "conecta y transmite seguridad", "distrae"],
                        "conecta y transmite seguridad",
                        "Mirar conecta con el público.",
                        "Crea cercanía.")),
                    ("Oratoria: cómo mirar",
                     mc("¿Cómo se hace bien el contacto visual?",
                        ["mirando al suelo", "barriendo la sala 3-5 seg por persona",
                         "fijándose en una sola persona"], "barriendo la sala 3-5 seg por persona",
                        "Se barre la sala con la mirada.",
                        "Repartir la mirada.")),
                    ("Oratoria: mirar al suelo",
                     mc("Mirar al suelo mientras se habla…",
                        ["conecta mejor", "evita la conexión con el público", "relaja"],
                        "evita la conexión con el público",
                        "Mirar al suelo rompe la conexión.",
                        "Pierdes al público.")),
                ],
            },
            {
                "orden": 3, "titulo": "Lenguaje corporal", "tipo": "practica",
                "contenido": (
                    "<h2>Lenguaje corporal</h2>"
                    "<p>El cuerpo comunica aunque no hables. Un lenguaje corporal positivo transmite "
                    "<b>seguridad</b> y <b>apertura</b>.</p>"
                    "<ul><li>Brazos abiertos: apertura.</li>"
                    "<li>Brazos cruzados: barrera / defensa.</li>"
                    "<li>Sonrisa: cercanía.</li></ul>"
                ),
                "ejercicios": [
                    ("Oratoria: brazos cruzados",
                     mc("Los brazos cruzados suelen transmitir…",
                        ["apertura", "barrera o defensa", "entusiasmo"],
                        "barrera o defensa",
                        "Los brazos cruzados son una barrera.",
                        "Cierran el cuerpo.")),
                    ("Oratoria: sonrisa",
                     mc("Una sonrisa natural transmite…",
                        ["lejanía", "cercanía", "autoritarismo"], "cercanía",
                        "La sonrisa acerca.",
                        "Genera empatía.")),
                    ("Oratoria: lenguaje corporal",
                     mc("El lenguaje corporal…",
                        ["no comunica", "comunica aunque no hables", "solo importa en TV"],
                        "comunica aunque no hables",
                        "El cuerpo siempre comunica.",
                        "No verbal.")),
                ],
            },
        ],
    },
    # ============ MÓDULO 3: Estructura del discurso ============
    {
        "orden": 3,
        "titulo": "Estructura del discurso",
        "descripcion": "Introducción, desarrollo y conclusión.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Introducción (captatio)", "tipo": "teoria",
                "contenido": (
                    "<h2>Introducción (captatio)</h2>"
                    "<p>La <b>introducción</b> (captatio benevolentiae) busca captar la atención y "
                    "ganarse al público.</p>"
                    "<p>Recursos: pregunta, anécdota, dato sorprendente, cita.</p>"
                    "<p>NO empezar disculpándose («perdón por los nervios»).</p>"
                ),
                "ejercicios": [
                    ("Oratoria: introducción",
                     mc("¿Qué busca la introducción de un discurso?",
                        ["resumir todo", "captar la atención", "cerrar el tema"],
                        "captar la atención",
                        "La introducción capta la atención.",
                        "Engancha al público.")),
                    ("Oratoria: qué NO en intro",
                     mc("¿Qué NO se debe hacer en la introducción?",
                        ["contar una anécdota", "disculparse por los nervios",
                         "hacer una pregunta"], "disculparse por los nervios",
                        "Disculparse resta credibilidad.",
                        "No pidas perdón.")),
                    ("Oratoria: duración intro",
                     mc("La introducción debe ser…",
                        ["muy larga", "breve (10-15% del discurso)", "la mitad del discurso"],
                        "breve (10-15% del discurso)",
                        "La introducción es breve.",
                        "Poca proporción.")),
                ],
            },
            {
                "orden": 2, "titulo": "Desarrollo", "tipo": "teoria",
                "contenido": (
                    "<h2>Desarrollo</h2>"
                    "<p>El <b>desarrollo</b> contiene las ideas principales del discurso.</p>"
                    "<p>Recomendaciones:</p>"
                    "<ul><li>2-3 ideas máximo.</li>"
                    "<li>Orden: del más importante al menos.</li>"
                    "<li>Cada idea con ejemplo o dato.</li></ul>"
                ),
                "ejercicios": [
                    ("Oratoria: desarrollo",
                     mc("¿Qué contiene el desarrollo de un discurso?",
                        ["solo anécdotas", "las ideas principales", "la despedida"],
                        "las ideas principales",
                        "El desarrollo lleva las ideas principales.",
                        "El núcleo del discurso.")),
                    ("Oratoria: cuántas ideas",
                     mc("¿Cuántas ideas principales conviene incluir?",
                        ["una sola", "2-3", "más de 10"], "2-3",
                        "2-3 ideas máximo, para que se recuerden.",
                        "Pocas y claras.")),
                    ("Oratoria: orden",
                     mc("¿En qué orden conviene presentar las ideas?",
                        ["del más al menos importante", "alfabético", "al azar"],
                        "del más al menos importante",
                        "Del más importante al menos.",
                        "Empieza fuerte.")),
                ],
            },
            {
                "orden": 3, "titulo": "Conclusión (peroratio)", "tipo": "practica",
                "contenido": (
                    "<h2>Conclusión (peroratio)</h2>"
                    "<p>La <b>conclusión</b> cierra el discurso y busca dejar huella.</p>"
                    "<p>Incluye:</p>"
                    "<ul><li>Resumen breve de lo dicho.</li>"
                    "<li>Llamada a la acción (si procede).</li>"
                    "<li>Frase final memorable.</li></ul>"
                    "<p>NO introducir ideas nuevas en la conclusión.</p>"
                ),
                "ejercicios": [
                    ("Oratoria: conclusión",
                     mc("La conclusión busca…",
                        ["introducir ideas nuevas", "dejar huella y cerrar", "alargar el discurso"],
                        "dejar huella y cerrar",
                        "La conclusión cierra y deja huella.",
                        "Cierre memorable.")),
                    ("Oratoria: qué incluye",
                     mc("¿Qué suele incluir la conclusión?",
                        ["solo anécdotas", "resumen + llamada a la acción", "disculpas"],
                        "resumen + llamada a la acción",
                        "Resumen + llamada a la acción.",
                        "Cierre con propósito.")),
                    ("Oratoria: qué NO en conclusión",
                     mc("¿Qué NO se debe hacer en la conclusión?",
                        ["resumir", "introducir ideas nuevas", "cerrar con una frase"],
                        "introducir ideas nuevas",
                        "No introducir ideas nuevas al final.",
                        "Nada nuevo.")),
                ],
            },
        ],
    },
    # ============ MÓDULO 4: Tipos de discurso ============
    {
        "orden": 4,
        "titulo": "Tipos de discurso",
        "descripcion": "Informativo, persuasivo y emotivo.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Discurso informativo", "tipo": "teoria",
                "contenido": (
                    "<h2>Discurso informativo</h2>"
                    "<p>El <b>discurso informativo</b> busca transmitir información clara y "
                    "objetiva.</p>"
                    "<p>Claves: lenguaje claro, sin adornos, estructura lógica, datos.</p>"
                    "<p>Ejemplos: conferencia, clase, noticia explicada.</p>"
                ),
                "ejercicios": [
                    ("Oratoria: informativo objetivo",
                     mc("El discurso informativo busca…",
                        ["convencer", "transmitir información clara", "emocionar"],
                        "transmitir información clara",
                        "El informativo informa.",
                        "Comunica datos.")),
                    ("Oratoria: informativo lenguaje",
                     mc("El lenguaje del discurso informativo debe ser…",
                        ["muy adornado", "claro y objetivo", "poético"],
                        "claro y objetivo",
                        "Claro y objetivo.",
                        "Sin adornos.")),
                    ("Oratoria: informativo ejemplo",
                     mc("¿Cuál es un ejemplo de discurso informativo?",
                        ["un mitin político", "una conferencia", "un brindis"],
                        "una conferencia",
                        "La conferencia informa.",
                        "Transmite conocimiento.")),
                ],
            },
            {
                "orden": 2, "titulo": "Discurso persuasivo", "tipo": "teoria",
                "contenido": (
                    "<h2>Discurso persuasivo</h2>"
                    "<p>El <b>discurso persuasivo</b> busca <b>convencer</b> al público.</p>"
                    "<p>Recursos: argumentos sólidos + emoción + credibilidad del orador.</p>"
                    "<p>Ejemplos: mitin político, venta, defensa de una causa.</p>"
                ),
                "ejercicios": [
                    ("Oratoria: persuasivo objetivo",
                     mc("El discurso persuasivo busca…",
                        ["informar", "convencer", "entretener"], "convencer",
                        "El persuasivo convence.",
                        "Cambia la opinión.")),
                    ("Oratoria: persuasivo recursos",
                     mc("¿Qué recursos usa el discurso persuasivo?",
                        ["solo datos", "argumentos + emoción + credibilidad",
                         "solo anécdotas"], "argumentos + emoción + credibilidad",
                        "Combina razón, emoción y credibilidad.",
                        "Tres frentes.")),
                    ("Oratoria: persuasivo ejemplo",
                     mc("¿Cuál es un ejemplo de discurso persuasivo?",
                        ["un manual", "un mitin político", "una enciclopedia"],
                        "un mitin político",
                        "El mitin busca convencer.",
                        "Política.")),
                ],
            },
            {
                "orden": 3, "titulo": "Discurso emotivo", "tipo": "practica",
                "contenido": (
                    "<h2>Discurso emotivo</h2>"
                    "<p>El <b>discurso emotivo</b> busca <b>emocionar</b> al público.</p>"
                    "<p>Recursos: anécdotas personales, imágenes sensoriales, historias.</p>"
                    "<p>Ejemplos: brindis, homenaje, discurso de graduación.</p>"
                ),
                "ejercicios": [
                    ("Oratoria: emotivo objetivo",
                     mc("El discurso emotivo busca…",
                        ["informar", "convencer", "emocionar"], "emocionar",
                        "El emotivo emociona.",
                        "Mueve sentimientos.")),
                    ("Oratoria: emotivo recursos",
                     mc("¿Qué recursos usa el discurso emotivo?",
                        ["solo datos", "anécdotas e imágenes sensoriales", "estadísticas"],
                        "anécdotas e imágenes sensoriales",
                        "Historias e imágenes sensoriales.",
                        "Lo que se siente.")),
                    ("Oratoria: emotivo ejemplo",
                     mc("¿Cuál es un ejemplo de discurso emotivo?",
                        ["un brindis", "un manual técnico", "un informe"],
                        "un brindis",
                        "El brindis es emotivo.",
                        "Momento especial.")),
                ],
            },
        ],
    },
]


PREGUNTAS_FINALES = [
    ("Proyectar la voz significa…",
     ["gritar todo el tiempo", "usar la respiración para llegar al fondo",
      "hablar muy bajo"], "usar la respiración para llegar al fondo"),
    ("La entonación es…",
     ["el volumen", "la variación del tono", "la velocidad"],
     "la variación del tono"),
    ("¿Para qué sirven las pausas en un discurso?",
     ["para rellenar", "para dar énfasis y respirar", "para acelerar"],
     "para dar énfasis y respirar"),
    ("La postura correcta al hablar en público es…",
     ["erguida y natural", "encorvada", "rígida como una estatua"],
     "erguida y natural"),
    ("El contacto visual con el público…",
     ["intimida", "conecta y transmite seguridad", "distrae"],
     "conecta y transmite seguridad"),
    ("Los brazos cruzados suelen transmitir…",
     ["apertura", "barrera o defensa", "entusiasmo"], "barrera o defensa"),
    ("¿Qué busca la introducción de un discurso?",
     ["resumir todo", "captar la atención", "cerrar el tema"], "captar la atención"),
    ("La conclusión busca…",
     ["introducir ideas nuevas", "dejar huella y cerrar", "alargar el discurso"],
     "dejar huella y cerrar"),
    ("El discurso persuasivo busca…",
     ["informar", "convencer", "entretener"], "convencer"),
    ("El discurso emotivo busca…",
     ["informar", "convencer", "emocionar"], "emocionar"),
]


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== REWRITE ORATORIA  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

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
                titulo="Evaluación final — Oratoria",
                defaults={
                    "descripcion": "Evaluación final del curso Oratoria.",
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