# scripts/_gen_ensayo_avanzado.py
# Reescribe Course 22 "Ensayo" con contenido real (qué es, estructura, estilo, tipos).
# Idempotente. Dry-run por defecto.
# Uso: python scripts\_gen_ensayo_avanzado.py [--apply]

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

CURSO_ID = 22


def mc(enunciado, opciones, correcta, retro, pista):
    return {"enunciado": enunciado, "opciones": opciones, "respuesta_correcta": correcta,
            "retroalimentacion_adaptativa": retro, "pista": pista}


MODULOS = [
    {
        "orden": 1, "titulo": "El ensayo: qué es",
        "descripcion": "Definición, diferencias con otros géneros y tipos.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Definición y características", "tipo": "teoria",
                "contenido": (
                    "<h2>Definición y características</h2>"
                    "<p>El <b>ensayo</b> es un texto argumentativo breve en el que el autor expone "
                    "su punto de vista sobre un tema, combinando reflexión personal con argumentación.</p>"
                    "<p>Características:</p><ul>"
                    "<li>Extensión breve o media.</li>"
                    "<li>Voz personal del autor (subjetividad).</li>"
                    "<li>Tono reflexivo y crítico.</li>"
                    "<li>Estructura libre: no sigue reglas fijas.</li></ul>"
                ),
                "ejercicios": [
                    ("Ensayo: qué es", mc("Un ensayo es…",
                        ["una novela corta", "un texto argumentativo con voz personal", "un poema"],
                        "un texto argumentativo con voz personal",
                        "El ensayo argumenta con voz personal.", "Texto breve y personal.")),
                    ("Ensayo: extensión", mc("El ensayo suele ser…",
                        ["muy extenso", "breve o medio", "siempre de 1 página"],
                        "breve o medio", "Suele ser breve o medio.", "No es una novela.")),
                    ("Ensayo: subjetividad", mc("En el ensayo, la voz del autor es…",
                        ["objetiva y neutra", "personal y reflexiva", "inexistente"],
                        "personal y reflexiva", "El ensayo tiene voz personal.",
                        "El autor opina.")),
                ],
            },
            {
                "orden": 2, "titulo": "Ensayo vs otros géneros", "tipo": "teoria",
                "contenido": (
                    "<h2>Ensayo vs otros géneros</h2>"
                    "<p>Diferencias clave:</p><ul>"
                    "<li><b>Ensayo vs artículo científico</b>: el ensayo tiene voz personal; el "
                    "artículo es objetivo.</li>"
                    "<li><b>Ensayo vs novela</b>: el ensayo argumenta; la novela narra.</li>"
                    "<li><b>Ensayo vs poema</b>: el ensayo razona; el poema expresa emoción.</li></ul>"
                ),
                "ejercicios": [
                    ("Ensayo vs artículo", mc("El ensayo se diferencia del artículo científico en que…",
                        ["es más largo", "tiene voz personal", "no tiene argumentos"],
                        "tiene voz personal", "El ensayo tiene voz personal.",
                        "El artículo es objetivo.")),
                    ("Ensayo vs novela", mc("El ensayo se diferencia de la novela porque…",
                        ["es más corto", "argumenta en lugar de narrar", "tiene personajes"],
                        "argumenta en lugar de narrar", "El ensayo argumenta.",
                        "La novela narra.")),
                    ("Ensayo vs poema", mc("El ensayo se diferencia del poema porque…",
                        ["razona en lugar de expresar emoción", "rima", "es más largo"],
                        "razona en lugar de expresar emoción", "El ensayo razona.",
                        "El poema emoción.")),
                ],
            },
            {
                "orden": 3, "titulo": "Tipos de ensayo", "tipo": "practica",
                "contenido": (
                    "<h2>Tipos de ensayo</h2>"
                    "<ul>"
                    "<li><b>Literario</b>: sobre obras, autores, estética.</li>"
                    "<li><b>Académico</b>: sobre temas de una disciplina, con citas.</li>"
                    "<li><b>Filosófico</b>: reflexiona sobre ideas abstractas.</li>"
                    "<li><b>Periodístico</b>: sobre temas de actualidad.</li></ul>"
                ),
                "ejercicios": [
                    ("Ensayo: literario", mc("Un ensayo sobre una novela es…",
                        ["literario", "académico", "periodístico"], "literario",
                        "Sobre obras literarias: literario.", "Sobre literatura.")),
                    ("Ensayo: académico", mc("Un ensayo con citas y bibliografía es…",
                        ["literario", "académico", "filosófico"], "académico",
                        "Con citas y bibliografía: académico.", "Para la universidad.")),
                    ("Ensayo: filosófico", mc("Un ensayo sobre 'el sentido de la vida' es…",
                        ["literario", "académico", "filosófico"], "filosófico",
                        "Sobre ideas abstractas: filosófico.", "Reflexión abstracta.")),
                ],
            },
        ],
    },
    {
        "orden": 2, "titulo": "Estructura del ensayo",
        "descripcion": "Introducción, desarrollo y conclusión.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Introducción con tesis", "tipo": "teoria",
                "contenido": (
                    "<h2>Introducción con tesis</h2>"
                    "<p>La introducción de un ensayo:</p><ul>"
                    "<li>Capta la atención (pregunta, anécdota, dato).</li>"
                    "<li>Presenta el tema.</li>"
                    "<li>Formula la <b>tesis</b>: la idea que se defiende.</li></ul>"
                    "<p>La tesis suele ir al final de la introducción.</p>"
                ),
                "ejercicios": [
                    ("Ensayo: tesis", mc("La tesis de un ensayo es…",
                        ["la primera frase", "la idea que se defiende", "la despedida"],
                        "la idea que se defiende", "La tesis es la idea central.",
                        "Lo que el autor defiende.")),
                    ("Ensayo: posición de la tesis", mc("La tesis suele ir…",
                        ["al inicio de la introducción", "al final de la introducción", "en la conclusión"],
                        "al final de la introducción", "Al final de la intro, tras captar la atención.",
                        "Cierra la intro.")),
                    ("Ensayo: qué NO en intro", mc("¿Qué NO debe hacer la introducción?",
                        ["captar la atención", "presentar el tema", "resolver el problema"],
                        "resolver el problema", "La intro no resuelve, plantea.",
                        "La resolución va al final.")),
                ],
            },
            {
                "orden": 2, "titulo": "Desarrollo argumentativo", "tipo": "teoria",
                "contenido": (
                    "<h2>Desarrollo argumentativo</h2>"
                    "<p>El desarrollo es la parte más extensa. Contiene:</p><ul>"
                    "<li>Los argumentos que sostienen la tesis.</li>"
                    "<li>Ejemplos, datos, citas.</li>"
                    "<li>Posibles objeciones y respuestas.</li></ul>"
                    "<p>Debe estar organizado en párrafos, cada uno con una idea.</p>"
                ),
                "ejercicios": [
                    ("Ensayo: desarrollo", mc("El desarrollo del ensayo contiene…",
                        ["la tesis", "los argumentos que la sostienen", "la despedida"],
                        "los argumentos que la sostienen", "El desarrollo argumenta.",
                        "Aquí van las razones.")),
                    ("Ensayo: organización", mc("Cada párrafo del desarrollo debe tener…",
                        ["una idea principal", "5 ideas", "una cita"], "una idea principal",
                        "Una idea por párrafo.", "Un párrafo, una idea.")),
                    ("Ensayo: objeciones", mc("En el desarrollo conviene…",
                        ["ignorar las objeciones", "anticipar objeciones y responderlas",
                         "evitar ejemplos"], "anticipar objeciones y responderlas",
                        "Anticipar objeciones fortalece.", "Contraargumentar.")),
                ],
            },
            {
                "orden": 3, "titulo": "Conclusión que cierra", "tipo": "practica",
                "contenido": (
                    "<h2>Conclusión que cierra</h2>"
                    "<p>La conclusión de un ensayo:</p><ul>"
                    "<li>Retoma la tesis (no la repite literalmente).</li>"
                    "<li>Resume los argumentos principales.</li>"
                    "<li>Cierra con una reflexión final o propuesta.</li></ul>"
                    "<p>No introduce ideas nuevas.</p>"
                ),
                "ejercicios": [
                    ("Ensayo: conclusión", mc("La conclusión del ensayo…",
                        ["introduce ideas nuevas", "retoma la tesis y cierra", "alarga el texto"],
                        "retoma la tesis y cierra", "Retoma la tesis sin repetirla.",
                        "Cierre.")),
                    ("Ensayo: qué NO", mc("¿Qué NO debe hacer la conclusión?",
                        ["resumir", "introducir ideas nuevas", "reflexionar"],
                        "introducir ideas nuevas", "Nada nuevo al final.",
                        "Todo ya dicho.")),
                    ("Ensayo: cierre", mc("Una buena conclusión…",
                        ["es neutra", "deja al lector pensando", "cambia de tema"],
                        "deja al lector pensando", "Deja huella.",
                        "Provoca reflexión.")),
                ],
            },
        ],
    },
    {
        "orden": 3, "titulo": "Estilo ensayístico",
        "descripcion": "Voz personal, citas y ritmo.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Voz personal y subjetividad", "tipo": "teoria",
                "contenido": (
                    "<h2>Voz personal y subjetividad</h2>"
                    "<p>El ensayo permite la <b>voz personal</b>: el autor puede usar 'yo', "
                    "expresar opiniones, dudar, ironizar.</p>"
                    "<p>Recursos típicos:</p><ul>"
                    "<li>Primera persona: «creo que», «opino».</li>"
                    "<li>Preguntas retóricas: «¿no es acaso…?».</li>"
                    "<li>Ironía y humor.</li></ul>"
                ),
                "ejercicios": [
                    ("Ensayo: voz personal", mc("El ensayo permite usar…",
                        ["solo tercera persona", "primera persona", "solo impersonal"],
                        "primera persona", "El ensayo permite 'yo'.", "Voz personal.")),
                    ("Ensayo: recursos", mc("¿Cuál es un recurso típico del ensayo?",
                        ["preguntas retóricas", "ecuaciones", "código binario"],
                        "preguntas retóricas", "Las preguntas retóricas son típicas.",
                        "Preguntar sin esperar respuesta.")),
                    ("Ensayo: subjetividad", mc("La subjetividad en el ensayo es…",
                        ["un error", "una característica", "obligatoria siempre"],
                        "una característica", "Es parte del género.",
                        "Es esperable.")),
                ],
            },
            {
                "orden": 2, "titulo": "Citas y referencias", "tipo": "teoria",
                "contenido": (
                    "<h2>Citas y referencias</h2>"
                    "<p>Las citas apoyan los argumentos. Deben ser:</p><ul>"
                    "<li>Pertinentes (relacionadas con el tema).</li>"
                    "<li>Breves (no copiar párrafos enteros).</li>"
                    "<li>Atribuidas (indicar autor y fuente).</li></ul>"
                    "<p>Tipos: cita textual (con comillas) y paráfrasis (con la idea del autor "
                    "en tus palabras).</p>"
                ),
                "ejercicios": [
                    ("Ensayo: cita textual", mc("Una cita textual va…",
                        ["sin comillas", "entre comillas", "en cursiva siempre"],
                        "entre comillas", "La cita textual lleva comillas.",
                        "Palabras exactas.")),
                    ("Ensayo: paráfrasis", mc("Una paráfrasis es…",
                        ["copiar literalmente", "la idea del autor en tus palabras", "un resumen del texto"],
                        "la idea del autor en tus palabras", "Parafrasear = decir con tus palabras.",
                        "Reformular.")),
                    ("Ensayo: atribución", mc("Toda cita debe…",
                        ["indicar autor y fuente", "ser anónima", "no llevar comillas"],
                        "indicar autor y fuente", "Atribuir siempre.",
                        "Autor + fuente.")),
                ],
            },
            {
                "orden": 3, "titulo": "Ritmo y párrafos", "tipo": "practica",
                "contenido": (
                    "<h2>Ritmo y párrafos</h2>"
                    "<p>El ensayo debe tener buen <b>ritmo</b>:</p><ul>"
                    "<li>Alternar oraciones largas y cortas.</li>"
                    "<li>Evitar la monotonía.</li>"
                    "<li>Párrafos de 3-6 oraciones (ni muy cortos ni muy largos).</li></ul>"
                    "<p>Los conectores guían el pensamiento del lector.</p>"
                ),
                "ejercicios": [
                    ("Ensayo: ritmo", mc("Un buen ensayo tiene…",
                        ["oraciones todas largas", "variedad de oraciones", "oraciones todas cortas"],
                        "variedad de oraciones", "Alternar largas y cortas.",
                        "Variedad.")),
                    ("Ensayo: párrafo", mc("Un párrafo típico tiene…",
                        ["1 oración", "3-6 oraciones", "20 oraciones"], "3-6 oraciones",
                        "3-6 oraciones es lo habitual.", "Ni muy corto ni muy largo.")),
                    ("Ensayo: conectores", mc("Los conectores…",
                        ["guían el pensamiento", "no son necesarios", "solo van al inicio"],
                        "guían el pensamiento", "Los conectores orientan.",
                        "Ayudan a seguir.")),
                ],
            },
        ],
    },
    {
        "orden": 4, "titulo": "Ensayo y pensamiento",
        "descripcion": "Literario, académico y filosófico.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Ensayo literario", "tipo": "teoria",
                "contenido": (
                    "<h2>Ensayo literario</h2>"
                    "<p>El <b>ensayo literario</b> trata sobre obras, autores o estética literaria.</p>"
                    "<p>Ejemplos: ensayos de Octavio Paz, Jorge Luis Borges, Susan Sontag.</p>"
                    "<p>Estilo: más libre, a veces poético, pero argumentado.</p>"
                ),
                "ejercicios": [
                    ("Ensayo: literario", mc("El ensayo literario trata sobre…",
                        ["matemáticas", "obras y autores", "política"],
                        "obras y autores", "Sobre literatura.",
                        "Sobre libros.")),
                    ("Ensayo: ejemplo", mc("Un ensayo sobre 'El Quijote' es…",
                        ["filosófico", "literario", "periodístico"], "literario",
                        "Sobre una obra literaria.", "Sobre un libro.")),
                    ("Ensayo: estilo", mc("El ensayo literario puede tener un estilo…",
                        ["poético", "burocrático", "matemático"], "poético",
                        "Más libre, a veces poético.", "Estilo libre.")),
                ],
            },
            {
                "orden": 2, "titulo": "Ensayo académico", "tipo": "teoria",
                "contenido": (
                    "<h2>Ensayo académico</h2>"
                    "<p>El <b>ensayo académico</b> es un trabajo universitario sobre un tema "
                    "específico, con citas, bibliografía y argumentación rigurosa.</p>"
                    "<p>Estilo: formal, objetivo, con estructura clara (intro-desarrollo-conclusión).</p>"
                    "<p>Se publica en revistas académicas o se entrega como trabajo de clase.</p>"
                ),
                "ejercicios": [
                    ("Ensayo: académico", mc("El ensayo académico se caracteriza por…",
                        ["voz personal sin citas", "citas y bibliografía", "ser poético"],
                        "citas y bibliografía", "Rigor académico.",
                        "Con fuentes.")),
                    ("Ensayo: dónde", mc("El ensayo académico se publica en…",
                        ["redes sociales", "revistas académicas", "periódicos deportivos"],
                        "revistas académicas", "En revistas académicas.",
                        "Contexto universitario.")),
                    ("Ensayo: estilo académico", mc("El estilo del ensayo académico es…",
                        ["informal", "formal y objetivo", "poético"], "formal y objetivo",
                        "Formal y objetivo.", "Sin coloquialismos.")),
                ],
            },
            {
                "orden": 3, "titulo": "Ensayo filosófico", "tipo": "practica",
                "contenido": (
                    "<h2>Ensayo filosófico</h2>"
                    "<p>El <b>ensayo filosófico</b> reflexiona sobre ideas abstractas: la verdad, "
                    "la libertad, la muerte, el sentido de la vida.</p>"
                    "<p>No busca certezas, sino explorar preguntas.</p>"
                    "<p>Ejemplos: Montaigne (creador del género), Ortega y Gasset.</p>"
                ),
                "ejercicios": [
                    ("Ensayo: filosófico", mc("El ensayo filosófico reflexiona sobre…",
                        ["recetas de cocina", "ideas abstractas", "deportes"],
                        "ideas abstractas", "Sobre ideas abstractas.",
                        "Preguntas profundas.")),
                    ("Ensayo: preguntas", mc("El ensayo filosófico busca…",
                        ["certezas absolutas", "explorar preguntas", "datos duros"],
                        "explorar preguntas", "Explora preguntas.",
                        "No dogmático.")),
                    ("Ensayo: padre del género", mc("¿Quién es considerado creador del ensayo moderno?",
                        ["Shakespeare", "Montaigne", "Cervantes"], "Montaigne",
                        "Montaigne creó el género.", "Autor francés del s. XVI.")),
                ],
            },
        ],
    },
]


PREGUNTAS_FINALES = [
    ("Un ensayo es…", ["una novela corta", "un texto argumentativo con voz personal", "un poema"],
     "un texto argumentativo con voz personal"),
    ("El ensayo se diferencia de la novela porque…",
     ["es más corto", "argumenta en lugar de narrar", "tiene personajes"],
     "argumenta en lugar de narrar"),
    ("Un ensayo con citas y bibliografía es…",
     ["literario", "académico", "filosófico"], "académico"),
    ("La tesis de un ensayo es…",
     ["la primera frase", "la idea que se defiende", "la despedida"],
     "la idea que se defiende"),
    ("La tesis suele ir…",
     ["al inicio de la introducción", "al final de la introducción", "en la conclusión"],
     "al final de la introducción"),
    ("Cada párrafo del desarrollo debe tener…",
     ["una idea principal", "5 ideas", "una cita"], "una idea principal"),
    ("La conclusión del ensayo…",
     ["introduce ideas nuevas", "retoma la tesis y cierra", "alarga el texto"],
     "retoma la tesis y cierra"),
    ("Una cita textual va…",
     ["sin comillas", "entre comillas", "en cursiva siempre"], "entre comillas"),
    ("Un párrafo típico tiene…",
     ["1 oración", "3-6 oraciones", "20 oraciones"], "3-6 oraciones"),
    ("¿Quién es considerado creador del ensayo moderno?",
     ["Shakespeare", "Montaigne", "Cervantes"], "Montaigne"),
]


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== REWRITE ENSAYO  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

    curso = Curso.objects.filter(id=CURSO_ID).first()
    if not curso:
        print(f"[ERROR] Curso id={CURSO_ID} no existe")
        return
    print(f"Curso: id={curso.id} '{curso.titulo}' (estado={curso.estado})\n")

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
                                "categoria": "lengua_a1", "nivel": 1,
                                "tipo": "multiple_choice", "puntos": 10,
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
                titulo="Evaluación final — Ensayo",
                defaults={
                    "descripcion": "Evaluación final del curso Ensayo.",
                    "tipo": "final", "preguntas_por_evaluacion": 10,
                    "tiempo_limite": 30, "puntaje_maximo": 100, "intentos_permitidos": 1,
                },
            )
            if created_ev:
                stats["eval_ok"] += 1
            print(f"   [{'OK' if created_ev else 'SKIP'}] id={eval_final.id} '{eval_final.titulo}'")

            for i, (enun, opcs, resp) in enumerate(PREGUNTAS_FINALES, start=1):
                preg, created_p = PreguntaEvaluacion.objects.get_or_create(
                    evaluacion=eval_final, orden=i,
                    defaults={"enunciado": enun, "tipo": "multiple",
                              "opciones": opcs, "respuesta_correcta": resp, "puntaje": 10},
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