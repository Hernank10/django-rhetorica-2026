# scripts/_gen_literatura_intermedio.py
# Reescribe Course 20 "Literatura" con contenido real (géneros, narrativa, lírica, historia).
# Idempotente. Dry-run por defecto.
# Uso: python scripts\_gen_literatura_intermedio.py [--apply]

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

CURSO_ID = 20


def mc(enunciado, opciones, correcta, retro, pista):
    return {"enunciado": enunciado, "opciones": opciones, "respuesta_correcta": correcta,
            "retroalimentacion_adaptativa": retro, "pista": pista}


MODULOS = [
    {
        "orden": 1, "titulo": "Géneros literarios",
        "descripcion": "Narrativa, lírica y dramática.",
        "lecciones": [
            {
                "orden": 1, "titulo": "La narrativa", "tipo": "teoria",
                "contenido": (
                    "<h2>La narrativa</h2>"
                    "<p>La <b>narrativa</b> cuenta una historia con personajes, acciones y un "
                    "narrador. Es el género de la novela, el cuento, la fábula, la epopeya.</p>"
                    "<p>Elementos clave: narrador, personajes, trama, espacio, tiempo.</p>"
                ),
                "ejercicios": [
                    ("Literatura: narrativa", mc("La narrativa…",
                        ["expresa emociones", "cuenta una historia", "argumenta"],
                        "cuenta una historia", "La narrativa cuenta historias.",
                        "Con personajes.")),
                    ("Literatura: narrativa ejemplo", mc("¿Cuál es narrativa?",
                        ["poema", "novela", "obra de teatro"], "novela",
                        "La novela es narrativa.", "Género del cuento.")),
                    ("Literatura: elemento", mc("¿Cuál es elemento de la narrativa?",
                        ["narrador", "métrica", "escenario teatral"], "narrador",
                        "El narrador es propio de la narrativa.", "Quien cuenta.")),
                ],
            },
            {
                "orden": 2, "titulo": "La lírica", "tipo": "teoria",
                "contenido": (
                    "<h2>La lírica</h2>"
                    "<p>La <b>lírica</b> es el género de la poesía: expresa emociones, sentimientos "
                    "e ideas con un lenguaje cuidado, musical.</p>"
                    "<p>Usa verso, rima, ritmo y figuras literarias.</p>"
                    "<p>Ejemplos: sonetos, odas, canciones, elegías.</p>"
                ),
                "ejercicios": [
                    ("Literatura: lírica", mc("La lírica…",
                        ["cuenta historias largas", "expresa emociones", "argumenta"],
                        "expresa emociones", "La lírica expresa emociones.",
                        "Sentimientos.")),
                    ("Literatura: lírica ejemplo", mc("¿Cuál es lírica?",
                        ["novela", "soneto", "obra de teatro"], "soneto",
                        "El soneto es lírico.", "Forma poética.")),
                    ("Literatura: recurso", mc("¿Qué recurso usa la lírica?",
                        ["rima", "personajes", "diálogos"], "rima",
                        "La rima es típica de la lírica.", "Sonido final.")),
                ],
            },
            {
                "orden": 3, "titulo": "La dramática", "tipo": "practica",
                "contenido": (
                    "<h2>La dramática</h2>"
                    "<p>La <b>dramática</b> (o teatro) es el género escrito para ser representado "
                    "en escena.</p>"
                    "<p>Se estructura en actos y escenas, con diálogos y acotaciones.</p>"
                    "<p>Ejemplos: comedia, tragedia, drama.</p>"
                ),
                "ejercicios": [
                    ("Literatura: dramática", mc("La dramática está escrita para…",
                        ["leer en voz alta", "ser representada en escena", "cantar"],
                        "ser representada en escena", "Teatro = representación.",
                        "Sobre un escenario.")),
                    ("Literatura: dramática ejemplo", mc("¿Cuál es dramática?",
                        ["poema", "novela", "tragedia"], "tragedia",
                        "La tragedia es dramática.", "Obra de teatro.")),
                    ("Literatura: dramática parte", mc("La dramática se divide en…",
                        ["versos", "actos y escenas", "párrafos"], "actos y escenas",
                        "Actos y escenas.", "Partes del teatro.")),
                ],
            },
        ],
    },
    {
        "orden": 2, "titulo": "La narrativa",
        "descripcion": "Cuento y novela, narrador, personajes y trama.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Cuento y novela", "tipo": "teoria",
                "contenido": (
                    "<h2>Cuento y novela</h2>"
                    "<p><b>Cuento</b>: narración breve, un solo conflicto, pocos personajes, "
                    "final rápido. Ej: 'El Principito', cuentos de Borges.</p>"
                    "<p><b>Novela</b>: narración extensa, varios conflictos, personajes "
                    "desarrollados, subtramas. Ej: 'Cien años de soledad'.</p>"
                ),
                "ejercicios": [
                    ("Literatura: cuento", mc("Un cuento es…",
                        ["una novela corta", "una narración breve con un conflicto",
                         "un poema narrativo"], "una narración breve con un conflicto",
                        "El cuento es breve y con un solo conflicto.",
                        "Corto y único.")),
                    ("Literatura: novela", mc("Una novela es…",
                        ["una narración breve", "una narración extensa", "un poema"],
                        "una narración extensa", "La novela es extensa.",
                        "Larga.")),
                    ("Literatura: diferencia", mc("La diferencia clave cuento/novela es…",
                        ["el tema", "la extensión y complejidad", "el idioma"],
                        "la extensión y complejidad", "La novela es más compleja.",
                        "Tamaño.")),
                ],
            },
            {
                "orden": 2, "titulo": "Narrador y punto de vista", "tipo": "teoria",
                "contenido": (
                    "<h2>Narrador y punto de vista</h2>"
                    "<p>El <b>narrador</b> es quien cuenta la historia.</p><ul>"
                    "<li><b>1ª persona</b>: «yo» — narrador protagonista o testigo.</li>"
                    "<li><b>3ª persona</b>: «él/ella» — narrador externo.</li>"
                    "<li><b>Omnisciente</b>: lo sabe todo (3ª persona).</li>"
                    "<li><b>Limitado</b>: solo sabe lo que sabe un personaje.</li></ul>"
                ),
                "ejercicios": [
                    ("Literatura: narrador", mc("El narrador es…",
                        ["el autor", "quien cuenta la historia", "el lector"],
                        "quien cuenta la historia", "El narrador cuenta.",
                        "Voz del relato.")),
                    ("Literatura: 1ª persona", mc("«Yo caminaba por la calle» usa narrador en…",
                        ["1ª persona", "3ª persona", "omnisciente"], "1ª persona",
                        "«Yo» = 1ª persona.", "El 'yo'.")),
                    ("Literatura: omnisciente", mc("El narrador omnisciente…",
                        ["solo ve lo de un personaje", "lo sabe todo", "no existe"],
                        "lo sabe todo", "Lo sabe todo.",
                        "Todo.")),
                ],
            },
            {
                "orden": 3, "titulo": "Personajes y trama", "tipo": "practica",
                "contenido": (
                    "<h2>Personajes y trama</h2>"
                    "<p><b>Personajes</b>:</p><ul>"
                    "<li><b>Principales</b>: protagonista y antagonista.</li>"
                    "<li><b>Secundarios</b>: apoyan la trama.</li></ul>"
                    "<p><b>Trama</b>: sucesión de acciones. Estructura clásica:</p>"
                    "<ul><li>Planteamiento → Nudo → Desenlace.</li></ul>"
                ),
                "ejercicios": [
                    ("Literatura: protagonista", mc("El protagonista es…",
                        ["el personaje principal", "el enemigo", "el narrador"],
                        "el personaje principal", "El protagonista es el principal.",
                        "El héroe.")),
                    ("Literatura: antagonista", mc("El antagonista es…",
                        ["el protagonista", "quien se opone al protagonista", "el narrador"],
                        "quien se opone al protagonista", "El antagonista se opone.",
                        "El villano.")),
                    ("Literatura: trama", mc("La estructura clásica de la trama es…",
                        ["planteamiento-nudo-desenlace", "verso-prosa", "inicio-fin"],
                        "planteamiento-nudo-desenlace", "Planteamiento, nudo, desenlace.",
                        "Tres partes.")),
                ],
            },
        ],
    },
    {
        "orden": 3, "titulo": "La lírica",
        "descripcion": "Poesía, figuras y métrica.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Poesía y verso", "tipo": "teoria",
                "contenido": (
                    "<h2>Poesía y verso</h2>"
                    "<p>La poesía se escribe en <b>verso</b> (cada línea) o en <b>prosa poética</b>.</p>"
                    "<p>El <b>verso</b> tiene ritmo, medida (número de sílabas) y a veces rima.</p>"
                    "<p>La <b>estrofa</b> es un grupo de versos.</p>"
                ),
                "ejercicios": [
                    ("Literatura: verso", mc("Un verso es…",
                        ["un párrafo", "una línea de poema", "una estrofa"],
                        "una línea de poema", "El verso es una línea.",
                        "Una línea.")),
                    ("Literatura: estrofa", mc("Una estrofa es…",
                        ["un grupo de versos", "un poema completo", "un párrafo"],
                        "un grupo de versos", "Grupo de versos.",
                        "Conjunto de versos.")),
                    ("Literatura: rima", mc("La rima es…",
                        ["la repetición de sonidos al final del verso", "el ritmo interno",
                         "el número de sílabas"], "la repetición de sonidos al final del verso",
                        "Rima = sonidos finales.", "Al final.")),
                ],
            },
            {
                "orden": 2, "titulo": "Figuras literarias", "tipo": "teoria",
                "contenido": (
                    "<h2>Figuras literarias</h2>"
                    "<p>Las figuras embellecen el lenguaje poético:</p><ul>"
                    "<li><b>Metáfora</b>: identificar dos cosas («tus ojos son dos luceros»).</li>"
                    "<li><b>Símil</b>: comparar con 'como' («fuerte como un roble»).</li>"
                    "<li><b>Personificación</b>: dar cualidades humanas a cosas («el viento susurra»).</li>"
                    "<li><b>Hipérbole</b>: exagerar («te lo dije mil veces»).</li></ul>"
                ),
                "ejercicios": [
                    ("Literatura: metáfora", mc("«Tus ojos son dos luceros» es una…",
                        ["metáfora", "hipérbole", "personificación"], "metáfora",
                        "Identifica dos cosas: metáfora.", "Sin 'como'.")),
                    ("Literatura: símil", mc("«Fuerte como un roble» es un…",
                        ["metáfora", "símil", "hipérbole"], "símil",
                        "Con 'como': símil.", "Lleva 'como'.")),
                    ("Literatura: hipérbole", mc("«Te lo dije mil veces» es una…",
                        ["hipérbole", "metáfora", "personificación"], "hipérbole",
                        "Exageración: hipérbole.", "Exagera.")),
                ],
            },
            {
                "orden": 3, "titulo": "Métrica básica", "tipo": "practica",
                "contenido": (
                    "<h2>Métrica básica</h2>"
                    "<p>La <b>métrica</b> cuenta las sílabas de cada verso.</p><ul>"
                    "<li>Arte menor: 2-8 sílabas.</li>"
                    "<li>Arte mayor: 9+ sílabas.</li></ul>"
                    "<p>Ejemplos:</p><ul>"
                    "<li>Octosílabo: 8 sílabas (romance).</li>"
                    "<li>Endecasílabo: 11 sílabas (soneto).</li></ul>"
                ),
                "ejercicios": [
                    ("Literatura: métrica", mc("La métrica estudia…",
                        ["el número de sílabas de los versos", "la rima", "los personajes"],
                        "el número de sílabas de los versos", "Cuenta sílabas.",
                        "Sílabas.")),
                    ("Literatura: arte mayor", mc("Un verso de 11 sílabas es de…",
                        ["arte menor", "arte mayor", "no existe"], "arte mayor",
                        "Más de 9 = arte mayor.", "9+.")),
                    ("Literatura: octosílabo", mc("Un verso de 8 sílabas es un…",
                        ["octosílabo", "endecasílabo", "soneto"], "octosílabo",
                        "Octo = 8.", "8 sílabas.")),
                ],
            },
        ],
    },
    {
        "orden": 4, "titulo": "Historia literaria",
        "descripcion": "Edad Media, Siglo de Oro y contemporánea.",
        "lecciones": [
            {
                "orden": 1, "titulo": "Edad Media y Renacimiento", "tipo": "teoria",
                "contenido": (
                    "<h2>Edad Media y Renacimiento</h2>"
                    "<p><b>Edad Media</b> (s. V-XV): literatura oral, cantares de gesta, "
                    "mester de juglaría y clerecía. Ej: 'Cantar de Mio Cid'.</p>"
                    "<p><b>Renacimiento</b> (s. XVI): recuperación de los clásicos, humanismo, "
                    "nuevas formas poéticas. Ej: Garcilaso de la Vega.</p>"
                ),
                "ejercicios": [
                    ("Literatura: Edad Media", mc("En la Edad Media predominaba…",
                        ["la novela impresa", "la literatura oral", "el cine"],
                        "la literatura oral", "Oral: cantares de gesta.",
                        "Se recitaba.")),
                    ("Literatura: Mio Cid", mc("El 'Cantar de Mio Cid' es de…",
                        ["Edad Media", "Renacimiento", "siglo XX"], "Edad Media",
                        "Cantar de gesta medieval.", "Medieval.")),
                    ("Literatura: Renacimiento", mc("El Renacimiento recuperó…",
                        ["los clásicos grecolatinos", "la imprenta", "el latín vulgar"],
                        "los clásicos grecolatinos", "Recuperación de clásicos.",
                        "Grecia y Roma.")),
                ],
            },
            {
                "orden": 2, "titulo": "Siglo de Oro", "tipo": "teoria",
                "contenido": (
                    "<h2>Siglo de Oro</h2>"
                    "<p>El <b>Siglo de Oro</b> (s. XVI-XVII) es el periodo de máximo esplendor de la "
                    "literatura española.</p>"
                    "<p>Autores:</p><ul>"
                    "<li><b>Cervantes</b>: 'Don Quijote' (1605, 1615).</li>"
                    "<li><b>Lope de Vega</b>: teatro ('Fuenteovejuna').</li>"
                    "<li><b>Quevedo y Góngora</b>: poesía (culteranismo y conceptismo).</li></ul>"
                ),
                "ejercicios": [
                    ("Literatura: Siglo de Oro", mc("El Siglo de Oro fue en…",
                        ["Edad Media", "s. XVI-XVII", "s. XX"], "s. XVI-XVII",
                        "Siglos XVI-XVII.", "Renacimiento + Barroco.")),
                    ("Literatura: Quijote", mc("«Don Quijote» lo escribió…",
                        ["Lope de Vega", "Cervantes", "Quevedo"], "Cervantes",
                        "Cervantes escribió el Quijote.", "Autor del Quijote.")),
                    ("Literatura: Lope", mc("Lope de Vega destacó en…",
                        ["teatro", "novela", "ensayo"], "teatro",
                        "Lope es dramaturgo.", "Teatro.")),
                ],
            },
            {
                "orden": 3, "titulo": "Literatura contemporánea", "tipo": "practica",
                "contenido": (
                    "<h2>Literatura contemporánea</h2>"
                    "<p>Siglos XIX-XXI:</p><ul>"
                    "<li><b>s. XIX</b>: Romanticismo, Realismo, Naturalismo.</li>"
                    "<li><b>s. XX</b>: Vanguardias, Generación del 27, Boom latinoamericano.</li>"
                    "<li><b>s. XXI</b>: literatura digital, autoficción.</li></ul>"
                ),
                "ejercicios": [
                    ("Literatura: s. XIX", mc("El Romanticismo y el Realismo son de…",
                        ["s. XV", "s. XIX", "s. XXI"], "s. XIX",
                        "Movimientos del s. XIX.", "Siglo XIX.")),
                    ("Literatura: Boom", mc("El Boom latinoamericano es del…",
                        ["s. XVI", "s. XIX", "s. XX"], "s. XX",
                        "Boom: s. XX.", "Siglo XX.")),
                    ("Literatura: autoficción", mc("La autoficción es típica del…",
                        ["s. XII", "s. XVIII", "s. XXI"], "s. XXI",
                        "Autoficción: s. XXI.", "Literatura reciente.")),
                ],
            },
        ],
    },
]


PREGUNTAS_FINALES = [
    ("La narrativa…", ["expresa emociones", "cuenta una historia", "argumenta"],
     "cuenta una historia"),
    ("La lírica…", ["cuenta historias largas", "expresa emociones", "argumenta"],
     "expresa emociones"),
    ("La dramática está escrita para…",
     ["leer en voz alta", "ser representada en escena", "cantar"],
     "ser representada en escena"),
    ("La diferencia clave cuento/novela es…",
     ["el tema", "la extensión y complejidad", "el idioma"],
     "la extensión y complejidad"),
    ("«Yo caminaba por la calle» usa narrador en…",
     ["1ª persona", "3ª persona", "omnisciente"], "1ª persona"),
    ("El antagonista es…",
     ["el protagonista", "quien se opone al protagonista", "el narrador"],
     "quien se opone al protagonista"),
    ("«Tus ojos son dos luceros» es una…",
     ["metáfora", "hipérbole", "personificación"], "metáfora"),
    ("Un verso de 11 sílabas es de…",
     ["arte menor", "arte mayor", "no existe"], "arte mayor"),
    ("El 'Cantar de Mio Cid' es de…",
     ["Edad Media", "Renacimiento", "siglo XX"], "Edad Media"),
    ("«Don Quijote» lo escribió…",
     ["Lope de Vega", "Cervantes", "Quevedo"], "Cervantes"),
]


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== REWRITE LITERATURA  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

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
                titulo="Evaluación final — Literatura",
                defaults={
                    "descripcion": "Evaluación final del curso Literatura.",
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