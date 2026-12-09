# scripts/_gen_retorica_intermedio.py
# Reescribe Course 17 "Retórica" con contenido real.
# Idempotente. Dry-run por defecto.
# Uso: python scripts\_gen_retorica_intermedio.py [--apply]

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

CURSO_ID = 17


def mc(enunciado, opciones, correcta, retro, pista):
    return {"enunciado": enunciado, "opciones": opciones, "respuesta_correcta": correcta,
            "retroalimentacion_adaptativa": retro, "pista": pista}


MODULOS = [
    {
        "orden": 1, "titulo": "¿Qué es la retórica?",
        "descripcion": "Definición, partes y orador/público.",
        "lecciones": [
            {"orden": 1, "titulo": "Definición y partes", "tipo": "teoria",
             "contenido": (
                 "<h2>Definición y partes</h2>"
                 "<p>La <b>retórica</b> es el arte de persuadir con el lenguaje.</p>"
                 "<p>Tradicionalmente tiene 5 partes:</p><ol>"
                 "<li><b>Inventio</b>: encontrar los argumentos.</li>"
                 "<li><b>Dispositio</b>: ordenarlos.</li>"
                 "<li><b>Elocutio</b>: expresarlos con estilo.</li>"
                 "<li><b>Memoria</b>: memorizarlos.</li>"
                 "<li><b>Actio</b>: pronunciarlos.</li></ol>"),
             "ejercicios": [
                 ("Retórica: qué es", mc("La retórica es…",
                    ["el arte de escribir novelas", "el arte de persuadir con el lenguaje", "la gramática"],
                    "el arte de persuadir con el lenguaje", "Arte de persuadir.", "Persuasión.")),
                 ("Retórica: partes", mc("¿Cuántas partes tiene la retórica clásica?",
                    ["3", "5", "7"], "5", "5 partes: inventio, dispositio, elocutio, memoria, actio.",
                    "Cinco.")),
                 ("Retórica: elocutio", mc("La <i>elocutio</i> es…",
                    ["encontrar argumentos", "expresarlos con estilo", "memorizarlos"],
                    "expresarlos con estilo", "Elocutio = estilo.", "Estilo.")),
             ]},
            {"orden": 2, "titulo": "El orador y el público", "tipo": "teoria",
             "contenido": (
                 "<h2>El orador y el público</h2>"
                 "<p>La retórica clásica distingue 3 medios de persuasión:</p><ul>"
                 "<li><b>Ethos</b>: credibilidad del orador.</li>"
                 "<li><b>Pathos</b>: emoción del público.</li>"
                 "<li><b>Logos</b>: argumentos lógicos.</li></ul>"
                 "<p>Los tres deben combinarse para persuadir eficazmente.</p>"),
             "ejercicios": [
                 ("Retórica: ethos", mc("<i>Ethos</i> es…",
                    ["la emoción", "la credibilidad del orador", "la lógica"],
                    "la credibilidad del orador", "Ethos = credibilidad.", "Credibilidad.")),
                 ("Retórica: pathos", mc("<i>Pathos</i> es…",
                    ["la emoción", "la credibilidad", "la lógica"], "la emoción",
                    "Pathos = emoción.", "Emoción.")),
                 ("Retórica: logos", mc("<i>Logos</i> es…",
                    ["la emoción", "la credibilidad", "la lógica"], "la lógica",
                    "Logos = lógica.", "Lógica.")),
             ]},
            {"orden": 3, "titulo": "Retórica clásica vs moderna", "tipo": "practica",
             "contenido": (
                 "<h2>Retórica clásica vs moderna</h2>"
                 "<p><b>Clásica</b>: centrada en el discurso oral y público (Grecia, Roma).</p>"
                 "<p><b>Moderna</b>: se aplica también al texto escrito, la publicidad, los medios.</p>"
                 "<p>Ambas comparten el objetivo: <b>persuadir</b>.</p>"),
             "ejercicios": [
                 ("Retórica: clásica", mc("La retórica clásica se centra en…",
                    ["el discurso oral público", "la publicidad", "el texto escrito"],
                    "el discurso oral público", "Oral y público.", "Oral.")),
                 ("Retórica: moderna", mc("La retórica moderna también se aplica a…",
                    ["solo discursos", "publicidad y medios", "nada"], "publicidad y medios",
                    "Se aplica a medios.", "Medios.")),
                 ("Retórica: objetivo", mc("El objetivo de la retórica es…",
                    ["informar", "persuadir", "entretener"], "persuadir", "Persuadir.",
                    "Convencer.")),
             ]},
        ],
    },
    {
        "orden": 2, "titulo": "Figuras de dicción",
        "descripcion": "Repetición, omisión y posición.",
        "lecciones": [
            {"orden": 1, "titulo": "Figuras de repetición", "tipo": "teoria",
             "contenido": (
                 "<h2>Figuras de repetición</h2>"
                 "<p>Repiten sonidos o palabras:</p><ul>"
                 "<li><b>Anáfora</b>: repetir al inicio de versos. «<i>Verde</i> que te quiero "
                 "<i>verde</i>».</li>"
                 "<li><b>Aliteración</b>: repetir sonidos. «El <i>ru</i>ido con <i>ru</i>mor de "
                 "<i>r</i>íos».</li>"
                 "<li><b>Anadiplosis</b>: terminar y empezar con la misma palabra. «...la <i>noche</i>; "
                 "<i>noche</i> que...».</li></ul>"),
             "ejercicios": [
                 ("Retórica: anáfora", mc("La anáfora repite…",
                    ["al final", "al inicio", "en el medio"], "al inicio",
                    "Al inicio.", "Inicio.")),
                 ("Retórica: aliteración", mc("La aliteración repite…",
                    ["palabras", "sonidos", "estructuras"], "sonidos", "Sonidos.",
                    "Sonidos.")),
                 ("Retórica: anadiplosis", mc("La anadiplosis repite…",
                    ["al final y al inicio", "solo al inicio", "solo al final"],
                    "al final y al inicio", "Final + inicio.",
                    "Final e inicio.")),
             ]},
            {"orden": 2, "titulo": "Figuras de omisión", "tipo": "teoria",
             "contenido": (
                 "<h2>Figuras de omisión</h2>"
                 "<p>Suprimen elementos:</p><ul>"
                 "<li><b>Elipsis</b>: omitir palabras sobreentendidas. «Yo, a mi casa; tú, a la "
                 "tuya».</li>"
                 "<li><b>Asíndeton</b>: omitir conjunciones. «Llegué, vi, vencí».</li>"
                 "<li><b>Zeugma</b>: omitir un elemento repetido. «Juan lee novelas; María, "
                 "poemas».</li></ul>"),
             "ejercicios": [
                 ("Retórica: elipsis", mc("La elipsis…",
                    ["repite palabras", "omite palabras sobreentendidas", "cambia el orden"],
                    "omite palabras sobreentendidas", "Omite.", "Omisión.")),
                 ("Retórica: asíndeton", mc("El asíndeton omite…",
                    ["conjunciones", "sustantivos", "verbos"], "conjunciones", "Sin conjunciones.",
                    "Conjunciones.")),
                 ("Retórica: 'Llegué, vi, vencí'", mc("«Llegué, vi, vencí» es un ejemplo de…",
                    ["anáfora", "asíndeton", "elipsis"], "asíndeton", "Sin conjunciones.",
                    "Sin 'y'.")),
             ]},
            {"orden": 3, "titulo": "Figuras de posición", "tipo": "practica",
             "contenido": (
                 "<h2>Figuras de posición</h2>"
                 "<p>Cambian el orden normal:</p><ul>"
                 "<li><b>Hipérbaton</b>: alterar el orden sintáctico. «Del monte en la ladera» "
                 "(por «en la ladera del monte»).</li>"
                 "<li><b>Quiasmo</b>: orden cruzado. «Cuando pitos flautas, cuando flautas pitos».</li></ul>"),
             "ejercicios": [
                 ("Retórica: hipérbaton", mc("El hipérbaton…",
                    ["repite sonidos", "altera el orden sintáctico", "omite palabras"],
                    "altera el orden sintáctico", "Altera el orden.", "Orden cambiado.")),
                 ("Retórica: quiasmo", mc("El quiasmo es…",
                    ["un orden cruzado", "una omisión", "una repetición"],
                    "un orden cruzado", "Cruzado.", "Cruz.")),
                 ("Retórica: ejemplo hipérbaton", mc("«Del monte en la ladera» es…",
                    ["hipérbaton", "elipsis", "anáfora"], "hipérbaton", "Orden alterado.",
                    "Orden.")),
             ]},
        ],
    },
    {
        "orden": 3, "titulo": "Tropos",
        "descripcion": "Metáfora, metonimia, ironía.",
        "lecciones": [
            {"orden": 1, "titulo": "Metáfora y símil", "tipo": "teoria",
             "contenido": (
                 "<h2>Metáfora y símil</h2>"
                 "<p><b>Metáfora</b>: identificar dos cosas. «Tus ojos son dos luceros».</p>"
                 "<p><b>Símil</b>: comparar con 'como'. «Fuerte como un roble».</p>"
                 "<p>La metáfora identifica; el símil compara.</p>"),
             "ejercicios": [
                 ("Retórica: metáfora", mc("La metáfora…",
                    ["compara con 'como'", "identifica dos cosas", "omite palabras"],
                    "identifica dos cosas", "Identifica.", "Identificación.")),
                 ("Retórica: símil", mc("El símil…",
                    ["identifica", "compara con 'como'", "exagera"], "compara con 'como'",
                    "Con 'como'.", "Comparación.")),
                 ("Retórica: 'luceros'", mc("«Tus ojos son dos luceros» es…",
                    ["símil", "metáfora", "hipérbole"], "metáfora", "Identificación.",
                    "Sin 'como'.")),
             ]},
            {"orden": 2, "titulo": "Metonimia y sinécdoque", "tipo": "teoria",
             "contenido": (
                 "<h2>Metonimia y sinécdoque</h2>"
                 "<p><b>Metonimia</b>: designar una cosa por otra relacionada. «Bebí una copa» "
                 "(por el contenido).</p>"
                 "<p><b>Sinécdoque</b>: designar el todo por la parte o viceversa. «Tiene muchas "
                 "primaveras» (por años).</p>"),
             "ejercicios": [
                 ("Retórica: metonimia", mc("La metonimia…",
                    ["designa una cosa por otra relacionada", "compara", "omite"],
                    "designa una cosa por otra relacionada", "Relación.", "Contigüidad.")),
                 ("Retórica: sinécdoque", mc("La sinécdoque…",
                    ["designa el todo por la parte", "identifica", "exagera"],
                    "designa el todo por la parte", "Todo por parte.", "Parte/todo.")),
                 ("Retórica: 'copa'", mc("«Bebí una copa» es…",
                    ["sinécdoque", "metonimia", "metáfora"], "metonimia",
                    "Recipiente por contenido.", "Contigüidad.")),
             ]},
            {"orden": 3, "titulo": "Ironía e hipérbole", "tipo": "practica",
             "contenido": (
                 "<h2>Ironía e hipérbole</h2>"
                 "<p><b>Ironía</b>: decir lo contrario de lo que se piensa. «¡Qué puntual!» (cuando "
                 "llega tarde).</p>"
                 "<p><b>Hipérbole</b>: exagerar. «Te lo dije mil veces».</p>"),
             "ejercicios": [
                 ("Retórica: ironía", mc("La ironía…",
                    ["exagera", "dice lo contrario de lo que piensa", "compara"],
                    "dice lo contrario de lo que piensa", "Contrario.", "Opuesto.")),
                 ("Retórica: hipérbole", mc("La hipérbole…",
                    ["dice lo contrario", "exagera", "compara"], "exagera", "Exagera.",
                    "Exageración.")),
                 ("Retórica: 'mil veces'", mc("«Te lo dije mil veces» es…",
                    ["ironía", "hipérbole", "metáfora"], "hipérbole", "Exageración.",
                    "Mil.")),
             ]},
        ],
    },
    {
        "orden": 4, "titulo": "Figuras de pensamiento",
        "descripcion": "Antítesis, personificación, apóstrofe.",
        "lecciones": [
            {"orden": 1, "titulo": "Antítesis y paradoja", "tipo": "teoria",
             "contenido": (
                 "<h2>Antítesis y paradoja</h2>"
                 "<p><b>Antítesis</b>: contraponer dos ideas. «Es tan corto el amor y tan largo "
                 "el olvido».</p>"
                 "<p><b>Paradoja</b>: unir ideas contradictorias. «Vivo sin vivir en mí».</p>"),
             "ejercicios": [
                 ("Retórica: antítesis", mc("La antítesis…",
                    ["exagera", "contrapone ideas", "compara"], "contrapone ideas",
                    "Contraposición.", "Opuestos.")),
                 ("Retórica: paradoja", mc("La paradoja…",
                    ["contrapone ideas", "une ideas contradictorias", "omite"],
                    "une ideas contradictorias", "Contradicción.", "Contradice.")),
                 ("Retórica: 'vivir sin vivir'", mc("«Vivo sin vivir en mí» es…",
                    ["antítesis", "paradoja", "ironía"], "paradoja", "Contradicción.",
                    "Contradice.")),
             ]},
            {"orden": 2, "titulo": "Personificación y apóstrofe", "tipo": "teoria",
             "contenido": (
                 "<h2>Personificación y apóstrofe</h2>"
                 "<p><b>Personificación</b>: dar cualidades humanas a cosas. «El viento susurra».</p>"
                 "<p><b>Apóstrofe</b>: dirigirse a alguien ausente o a una cosa. «¡Oh, mar, "
                 "cuántas veces...!».</p>"),
             "ejercicios": [
                 ("Retórica: personificación", mc("La personificación…",
                    ["da cualidades humanas a cosas", "exagera", "compara"],
                    "da cualidades humanas a cosas", "Cosas humanizadas.", "Humaniza.")),
                 ("Retórica: apóstrofe", mc("El apóstrofe…",
                    ["se dirige a alguien ausente", "exagera", "repite"],
                    "se dirige a alguien ausente", "Dirigirse a ausente.",
                    "Interpelación.")),
                 ("Retórica: 'viento susurra'", mc("«El viento susurra» es…",
                    ["apóstrofe", "personificación", "antítesis"], "personificación",
                    "Viento humanizado.", "Susurra.")),
             ]},
            {"orden": 3, "titulo": "Interrogación y exclamación retóricas", "tipo": "practica",
             "contenido": (
                 "<h2>Interrogación y exclamación retóricas</h2>"
                 "<p><b>Interrogación retórica</b>: pregunta que no espera respuesta. «¿No es "
                 "acaso hermoso?».</p>"
                 "<p><b>Exclamación retórica</b>: exclamación con carga emotiva. «¡Qué hermoso "
                 "es el mar!».</p>"),
             "ejercicios": [
                 ("Retórica: interrogación", mc("La interrogación retórica…",
                    ["espera respuesta", "no espera respuesta", "exagera"],
                    "no espera respuesta", "Sin respuesta.", "Falsa pregunta.")),
                 ("Retórica: exclamación", mc("La exclamación retórica…",
                    ["informa", "expresa emoción", "pregunta"], "expresa emoción",
                    "Emoción.", "Exclama.")),
                 ("Retórica: '¿no es acaso...?'", mc("«¿No es acaso hermoso?» es…",
                    ["exclamación", "interrogación retórica", "ironía"], "interrogación retórica",
                    "Sin respuesta esperada.", "Pregunta.")),
             ]},
        ],
    },
]


PREGUNTAS_FINALES = [
    ("La retórica es…",
     ["el arte de escribir novelas", "el arte de persuadir con el lenguaje", "la gramática"],
     "el arte de persuadir con el lenguaje"),
    ("¿Cuántas partes tiene la retórica clásica?", ["3", "5", "7"], "5"),
    ("<i>Ethos</i> es…",
     ["la emoción", "la credibilidad del orador", "la lógica"], "la credibilidad del orador"),
    ("La anáfora repite…", ["al final", "al inicio", "en el medio"], "al inicio"),
    ("La aliteración repite…", ["palabras", "sonidos", "estructuras"], "sonidos"),
    ("La elipsis…",
     ["repite palabras", "omite palabras sobreentendidas", "cambia el orden"],
     "omite palabras sobreentendidas"),
    ("«Tus ojos son dos luceros» es…", ["símil", "metáfora", "hipérbole"], "metáfora"),
    ("La hipérbole…", ["dice lo contrario", "exagera", "compara"], "exagera"),
    ("La personificación…",
     ["da cualidades humanas a cosas", "exagera", "compara"],
     "da cualidades humanas a cosas"),
    ("La interrogación retórica…",
     ["espera respuesta", "no espera respuesta", "exagera"], "no espera respuesta"),
]


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== REWRITE RETÓRICA  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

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
                            titulo=ej_titulo, categoria="lengua_a1",
                            defaults={"categoria": "lengua_a1", "nivel": 1,
                                      "tipo": "multiple_choice", "puntos": 10,
                                      "contenido": ej_cont},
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
                curso=curso, titulo="Evaluación final — Retórica",
                defaults={"descripcion": "Evaluación final del curso Retórica.",
                          "tipo": "final", "preguntas_por_evaluacion": 10,
                          "tiempo_limite": 30, "puntaje_maximo": 100, "intentos_permitidos": 1},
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