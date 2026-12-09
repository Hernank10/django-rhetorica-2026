# scripts/_gen_comprensión_lectora_intermedio.py
# Reescribe Course 21 "comprensión_lectora" con contenido real.
# Idempotente. Dry-run por defecto.
# Uso: python scripts\_gen_poesia_intermedio.py [--apply]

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

CURSO_ID = 19


def mc(enunciado, opciones, correcta, retro, pista):
    return {"enunciado": enunciado, "opciones": opciones, "respuesta_correcta": correcta,
            "retroalimentacion_adaptativa": retro, "pista": pista}


MODULOS = [
    {
        "orden": 1, "titulo": "Antes de leer",
        "descripcion": "Objetivos, predecir y activar conocimientos previos.",
        "lecciones": [
            {"orden": 1, "titulo": "Objetivos de lectura", "tipo": "teoria",
             "contenido": (
                 "<h2>Objetivos de lectura</h2>"
                 "<p>Antes de leer, pregúntate: <b>¿para qué leo?</b></p><ul>"
                 "<li>Informarme (noticia, artículo).</li>"
                 "<li>Disfrutar (novela, poema).</li>"
                 "<li>Aprender (manual, ensayo).</li>"
                 "<li>Buscar un dato (diccionario, guía).</li></ul>"
                 "<p>El objetivo guía la velocidad y la profundidad de la lectura.</p>"),
             "ejercicios": [
                 ("Comprensión: objetivo", mc("Leer un diccionario para buscar una palabra tiene objetivo…",
                    ["disfrutar", "informarse", "buscar un dato"], "buscar un dato",
                    "Buscar un dato concreto.", "Consulta.")),
                 ("Comprensión: novela", mc("Leer una novela tiene objetivo principal…",
                    ["disfrutar", "buscar un dato", "aprobar un examen"], "disfrutar",
                    "Novela: disfrutar.", "Placer.")),
                 ("Comprensión: objetivo guía", mc("El objetivo de lectura guía…",
                    ["la velocidad y profundidad", "el título", "el autor"], 
                    "la velocidad y profundidad", "Guía cómo lees.", "Cómo leer.")),
             ]},
            {"orden": 2, "titulo": "Predecir y anticipar", "tipo": "teoria",
             "contenido": (
                 "<h2>Predecir y anticipar</h2>"
                 "<p>Antes y durante la lectura, el lector <b>anticipa</b> lo que vendrá:</p><ul>"
                 "<li>Por el <b>título</b>: ¿de qué tratará?</li>"
                 "<li>Por el <b>subtítulo</b> o la imagen.</li>"
                 "<li>Por lo ya leído: ¿qué viene después?</li></ul>"
                 "<p>Predecir mejora la comprensión: activa la mente.</p>"),
             "ejercicios": [
                 ("Comprensión: predecir", mc("Predecir es…",
                    ["adivinar el final exacto", "anticipar lo que vendrá", "saltarse partes"],
                    "anticipar lo que vendrá", "Anticipar el contenido.",
                    "Anticipación.")),
                 ("Comprensión: título", mc("El título ayuda a…",
                    ["decorar el texto", "predecir el contenido", "cerrar el libro"],
                    "predecir el contenido", "El título orienta.", "Pista inicial.")),
                 ("Comprensión: predecir mejora", mc("Predecir durante la lectura…",
                    ["estorba", "mejora la comprensión", "no influye"],
                    "mejora la comprensión", "Activa la mente.", "Ayuda.")),
             ]},
            {"orden": 3, "titulo": "Activar conocimientos previos", "tipo": "practica",
             "contenido": (
                 "<h2>Activar conocimientos previos</h2>"
                 "<p>Antes de leer, piensa en lo que ya sabes sobre el tema.</p>"
                 "<p>Ejemplo: si vas a leer sobre el Renacimiento, recuerda: ¿qué sé de esa época? "
                 "¿Qué personajes conozco?</p>"
                 "<p>Lo que ya sabes te ayuda a entender lo nuevo.</p>"),
             "ejercicios": [
                 ("Comprensión: previos", mc("Activar conocimientos previos es…",
                    ["pensar en lo que ya sabes del tema", "leer muy rápido", "saltarse párrafos"],
                    "pensar en lo que ya sabes del tema", "Conectar con lo previo.",
                    "Conectar.")),
                 ("Comprensión: para qué", mc("Los conocimientos previos…",
                    ["estorban", "ayudan a entender lo nuevo", "se olvidan"],
                    "ayudan a entender lo nuevo", "Facilitan la comprensión.",
                    "Anclaje.")),
                 ("Comprensión: ejemplo", mc("Si lees sobre el Renacimiento, primero…",
                    ["recuerdas lo que sabes", "olvidas todo", "cambias de tema"],
                    "recuerdas lo que sabes", "Recuperas lo que sabes.",
                    "Memoria.")),
             ]},
        ],
    },
    {
        "orden": 2, "titulo": "Durante la lectura",
        "descripcion": "Idea principal, inferencias y vocabulario.",
        "lecciones": [
            {"orden": 1, "titulo": "Idea principal y secundarias", "tipo": "teoria",
             "contenido": (
                 "<h2>Idea principal y secundarias</h2>"
                 "<p>En cada párrafo hay:</p><ul>"
                 "<li><b>Idea principal</b>: lo esencial.</li>"
                 "<li><b>Ideas secundarias</b>: ejemplos, detalles, datos que la apoyan.</li></ul>"
                 "<p>Suele ir al inicio o al final del párrafo.</p>"),
             "ejercicios": [
                 ("Comprensión: principal", mc("La idea principal es…",
                    ["lo esencial del párrafo", "un ejemplo", "una cita"],
                    "lo esencial del párrafo", "Lo esencial.", "Lo central.")),
                 ("Comprensión: secundarias", mc("Las ideas secundarias…",
                    ["son lo esencial", "apoyan la principal", "no existen"],
                    "apoyan la principal", "Apoyan con ejemplos y datos.",
                    "Soporte.")),
                 ("Comprensión: posición", mc("La idea principal suele ir…",
                    ["al inicio o al final", "siempre en el medio", "en el título"],
                    "al inicio o al final", "Inicio o final del párrafo.",
                    "Extremos.")),
             ]},
            {"orden": 2, "titulo": "Inferencias", "tipo": "teoria",
             "contenido": (
                 "<h2>Inferencias</h2>"
                 "<p>Una <b>inferencia</b> es deducir información que no está explícita en el texto.</p>"
                 "<p>Ejemplo: «Juan salió con paraguas» → inferimos que llueve o va a llover.</p>"
                 "<p>Las inferencias requieren unir el texto con lo que ya sabes.</p>"),
             "ejercicios": [
                 ("Comprensión: inferir", mc("Inferir es…",
                    ["copiar el texto", "deducir lo no explícito", "resumir"],
                    "deducir lo no explícito", "Deducir lo implícito.",
                    "Deducción.")),
                 ("Comprensión: paraguas", mc("«Juan salió con paraguas». Inferimos que…",
                    ["hace sol", "llueve o va a llover", "es de noche"],
                    "llueve o va a llover", "Paraguas → lluvia.",
                    "Implicación.")),
                 ("Comprensión: inferencia requiere", mc("Las inferencias requieren…",
                    ["leer rápido", "unir texto con lo que sabes", "ignorar el contexto"],
                    "unir texto con lo que sabes", "Unen texto + conocimiento.",
                    "Conexión.")),
             ]},
            {"orden": 3, "titulo": "Vocabulario en contexto", "tipo": "practica",
             "contenido": (
                 "<h2>Vocabulario en contexto</h2>"
                 "<p>Cuando encuentras una palabra desconocida:</p><ul>"
                 "<li>Usa el <b>contexto</b>: las palabras de alrededor.</li>"
                 "<li>Piensa en la <b>raíz</b>: ¿se parece a otra palabra que conoces?</li>"
                 "<li>Solo al final, consulta el diccionario.</li></ul>"),
             "ejercicios": [
                 ("Comprensión: contexto", mc("Para entender una palabra desconocida, primero…",
                    ["consultar el diccionario", "usar el contexto", "saltarla"],
                    "usar el contexto", "Primero el contexto.",
                    "Alrededor.")),
                 ("Comprensión: raíz", mc("Si una palabra se parece a otra que conoces, puedes…",
                    ["inferir su significado", "ignorarla", "cambiarla"],
                    "inferir su significado", "Raíz parecida → significado similar.",
                    "Familia.")),
                 ("Comprensión: diccionario", mc("El diccionario se consulta…",
                    ["siempre primero", "al final, si el contexto no basta", "nunca"],
                    "al final, si el contexto no basta", "Diccionario: último recurso.",
                    "Después.")),
             ]},
        ],
    },
    {
        "orden": 3, "titulo": "Después de leer",
        "descripcion": "Resumen, evaluación crítica y relación.",
        "lecciones": [
            {"orden": 1, "titulo": "Resumen y síntesis", "tipo": "teoria",
             "contenido": (
                 "<h2>Resumen y síntesis</h2>"
                 "<p><b>Resumen</b>: condensar el texto conservando sus ideas principales.</p>"
                 "<p><b>Síntesis</b>: combinar información de varias fuentes o partes.</p>"
                 "<p>Un buen resumen debe ser breve, fiel y objetivo.</p>"),
             "ejercicios": [
                 ("Comprensión: resumen", mc("Resumir es…",
                    ["copiar el texto", "condensar lo esencial", "opinar"],
                    "condensar lo esencial", "Resumen = lo esencial.",
                    "Síntesis.")),
                 ("Comprensión: síntesis", mc("Una síntesis combina…",
                    ["solo una fuente", "varias fuentes o partes", "solo opiniones"],
                    "varias fuentes o partes", "Combina varias fuentes.",
                    "Unión.")),
                 ("Comprensión: resumen bueno", mc("Un buen resumen es…",
                    ["largo", "breve, fiel y objetivo", "con opiniones"],
                    "breve, fiel y objetivo", "Breve + fiel + objetivo.",
                    "Tres criterios.")),
             ]},
            {"orden": 2, "titulo": "Evaluación crítica", "tipo": "teoria",
             "contenido": (
                 "<h2>Evaluación crítica</h2>"
                 "<p>Después de leer, evalúa el texto:</p><ul>"
                 "<li>¿Es <b>fiable</b> el autor?</li>"
                 "<li>¿Los argumentos son <b>sólidos</b>?</li>"
                 "<li>¿Hay <b>sesgos</b> o falacias?</li>"
                 "<li>¿Coincide con otras fuentes?</li></ul>"),
             "ejercicios": [
                 ("Comprensión: crítico", mc("La evaluación crítica busca…",
                    ["aceptar todo", "valorar fiabilidad y solidez", "memorizar"],
                    "valorar fiabilidad y solidez", "Valorar calidad.", "Criterio.")),
                 ("Comprensión: sesgo", mc("Un sesgo es…",
                    ["una verdad objetiva", "una inclinación parcial", "una cita"],
                    "una inclinación parcial", "Sesgo = parcialidad.",
                    "Inclinación.")),
                 ("Comprensión: comparar", mc("Comparar con otras fuentes es…",
                    ["innecesario", "útil para evaluar", "prohibido"],
                    "útil para evaluar", "Comparar ayuda.", "Contraste.")),
             ]},
            {"orden": 3, "titulo": "Relación con otros textos", "tipo": "practica",
             "contenido": (
                 "<h2>Relación con otros textos</h2>"
                 "<p>Un buen lector conecta lo leído con:</p><ul>"
                 "<li>Otros textos del mismo tema.</li>"
                 "<li>Su propia experiencia.</li>"
                 "<li>Otros autores que ha leído.</li></ul>"
                 "<p>Las conexiones enriquecen la comprensión.</p>"),
             "ejercicios": [
                 ("Comprensión: conectar", mc("Conectar un texto con otros textos…",
                    ["estorba", "enriquece la comprensión", "no influye"],
                    "enriquece la comprensión", "Conectar enriquece.",
                    "Relación.")),
                 ("Comprensión: conexión", mc("Las conexiones pueden ser con…",
                    ["solo otros textos", "otros textos, experiencias, autores", "nada"],
                    "otros textos, experiencias, autores", "Varias fuentes.",
                    "Múltiples.")),
                 ("Comprensión: enriquecer", mc("Relacionar textos…",
                    ["limita", "enriquece", "confunde"], "enriquece",
                    "Enriquece la comprensión.", "Aporta.")),
             ]},
        ],
    },
    {
        "orden": 4, "titulo": "Tipos de lectura",
        "descripcion": "Literal, inferencial y crítica.",
        "lecciones": [
            {"orden": 1, "titulo": "Lectura literal", "tipo": "teoria",
             "contenido": (
                 "<h2>Lectura literal</h2>"
                 "<p>La <b>lectura literal</b> extrae información explícita del texto.</p>"
                 "<p>Preguntas típicas: ¿quién? ¿qué? ¿cuándo? ¿dónde?</p>"
                 "<p>Es el primer nivel de comprensión: entender lo que dice el texto.</p>"),
             "ejercicios": [
                 ("Comprensión: literal", mc("La lectura literal extrae…",
                    ["lo implícito", "información explícita", "opiniones"],
                    "información explícita", "Lo explícito.", "Lo que dice.")),
                 ("Comprensión: literal preguntas", mc("Preguntas típicas de lectura literal:",
                    ["¿por qué?", "¿quién, qué, cuándo?", "¿qué opinas?"],
                    "¿quién, qué, cuándo?", "Quién, qué, cuándo, dónde.",
                    "Datos.")),
                 ("Comprensión: literal nivel", mc("La lectura literal es…",
                    ["el primer nivel", "el más profundo", "irrelevante"],
                    "el primer nivel", "Primer nivel.", "Base.")),
             ]},
            {"orden": 2, "titulo": "Lectura inferencial", "tipo": "teoria",
             "contenido": (
                 "<h2>Lectura inferencial</h2>"
                 "<p>La <b>lectura inferencial</b> va más allá de lo literal: deduce lo que no está "
                 "explícito.</p>"
                 "<p>Preguntas típicas: ¿qué quiere decir? ¿qué se deduce? ¿por qué pasó?</p>"
                 "<p>Requiere unir el texto con conocimientos previos.</p>"),
             "ejercicios": [
                 ("Comprensión: inferencial", mc("La lectura inferencial…",
                    ["copia lo explícito", "deduce lo implícito", "ignora el texto"],
                    "deduce lo implícito", "Deduce lo implícito.", "Deducción.")),
                 ("Comprensión: inferencial preguntas", mc("Preguntas típicas de lectura inferencial:",
                    ["¿quién?", "¿qué se deduce?", "¿dónde?"], "¿qué se deduce?",
                    "Qué se deduce.", "Deducción.")),
                 ("Comprensión: inferencial requiere", mc("La lectura inferencial requiere…",
                    ["solo el texto", "texto + conocimientos previos", "solo el título"],
                    "texto + conocimientos previos", "Une texto + previos.",
                    "Conexión.")),
             ]},
            {"orden": 3, "titulo": "Lectura crítica", "tipo": "practica",
             "contenido": (
                 "<h2>Lectura crítica</h2>"
                 "<p>La <b>lectura crítica</b> evalúa el texto: intención del autor, fiabilidad, "
                 "argumentos.</p>"
                 "<p>Preguntas típicas: ¿es fiable? ¿qué intención tiene? ¿qué dice y qué omite?</p>"
                 "<p>Es el nivel más profundo: no solo entender, sino juzgar.</p>"),
             "ejercicios": [
                 ("Comprensión: crítica", mc("La lectura crítica…",
                    ["solo entiende", "evalúa el texto", "copia al autor"],
                    "evalúa el texto", "Evalúa.", "Juzga.")),
                 ("Comprensión: crítica preguntas", mc("Preguntas típicas de lectura crítica:",
                    ["¿quién?", "¿qué se deduce?", "¿es fiable?"], "¿es fiable?",
                    "Fiabilidad.", "Valoración.")),
                 ("Comprensión: crítica nivel", mc("La lectura crítica es…",
                    ["el nivel más básico", "el nivel más profundo", "irrelevante"],
                    "el nivel más profundo", "Más profundo.", "Nivel superior.")),
             ]},
        ],
    },
]


PREGUNTAS_FINALES = [
    ("Leer un diccionario para buscar una palabra tiene objetivo…",
     ["disfrutar", "informarse", "buscar un dato"], "buscar un dato"),
    ("El título ayuda a…",
     ["decorar el texto", "predecir el contenido", "cerrar el libro"], "predecir el contenido"),
    ("Activar conocimientos previos es…",
     ["pensar en lo que ya sabes del tema", "leer muy rápido", "saltarse párrafos"],
     "pensar en lo que ya sabes del tema"),
    ("La idea principal es…",
     ["lo esencial del párrafo", "un ejemplo", "una cita"], "lo esencial del párrafo"),
    ("Inferir es…",
     ["copiar el texto", "deducir lo no explícito", "resumir"], "deducir lo no explícito"),
    ("Para entender una palabra desconocida, primero…",
     ["consultar el diccionario", "usar el contexto", "saltarla"], "usar el contexto"),
    ("Resumir es…",
     ["copiar el texto", "condensar lo esencial", "opinar"], "condensar lo esencial"),
    ("La evaluación crítica busca…",
     ["aceptar todo", "valorar fiabilidad y solidez", "memorizar"],
     "valorar fiabilidad y solidez"),
    ("La lectura literal extrae…",
     ["lo implícito", "información explícita", "opiniones"], "información explícita"),
    ("La lectura crítica…",
     ["solo entiende", "evalúa el texto", "copia al autor"], "evalúa el texto"),
]


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== REWRITE COMPRENSIÓN LECTORA  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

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
                curso=curso, titulo="Evaluación final — Comprensión Lectora",
                defaults={"descripcion": "Evaluación final del curso comprensión_lectora.",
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