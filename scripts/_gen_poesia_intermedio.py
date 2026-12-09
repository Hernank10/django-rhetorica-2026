# scripts/_gen_poesia_intermedio.py
# Reescribe Course 21 "Poesía" con contenido real.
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

CURSO_ID = 21


def mc(enunciado, opciones, correcta, retro, pista):
    return {"enunciado": enunciado, "opciones": opciones, "respuesta_correcta": correcta,
            "retroalimentacion_adaptativa": retro, "pista": pista}


MODULOS = [
    {
        "orden": 1, "titulo": "El lenguaje poético",
        "descripcion": "Denotación, connotación y ritmo interno.",
        "lecciones": [
            {"orden": 1, "titulo": "Denotación vs connotación", "tipo": "teoria",
             "contenido": (
                 "<h2>Denotación vs connotación</h2>"
                 "<p><b>Denotación</b>: significado objetivo de una palabra. «Rosa» = flor.</p>"
                 "<p><b>Connotación</b>: significado subjetivo, asociaciones. «Rosa» = amor, belleza, "
                 "pasión.</p>"
                 "<p>La poesía explota la connotación: dice más de lo que las palabras literalmente significan.</p>"),
             "ejercicios": [
                 ("Poesía: denotación", mc("La denotación es…",
                    ["el significado objetivo", "el significado subjetivo", "la rima"],
                    "el significado objetivo", "Denotación = significado literal.", "Objetivo.")),
                 ("Poesía: connotación", mc("La connotación es…",
                    ["el significado literal", "el significado subjetivo", "la métrica"],
                    "el significado subjetivo", "Connotación = asociaciones.", "Lo que sugiere.")),
                 ("Poesía: 'rosa' connotativa", mc("En un poema, 'rosa' puede connotar…",
                    ["solo flor", "amor y belleza", "una planta"], "amor y belleza",
                    "La rosa connota amor, belleza.", "Símbolo.")),
             ]},
            {"orden": 2, "titulo": "Lenguaje figurado", "tipo": "teoria",
             "contenido": (
                 "<h2>Lenguaje figurado</h2>"
                 "<p>La poesía usa <b>lenguaje figurado</b>: las palabras no se usan en sentido literal "
                 "sino figurado.</p>"
                 "<p>Ejemplos:</p><ul>"
                 "<li>«Tus cabellos son oro» → metáfora (cabello rubio, valioso).</li>"
                 "<li>«El viento llora» → personificación.</li></ul>"),
             "ejercicios": [
                 ("Poesía: figurado", mc("El lenguaje figurado…",
                    ["usa palabras en sentido literal", "usa palabras en sentido figurado",
                     "es siempre ambiguo"], "usa palabras en sentido figurado",
                    "Figurado = no literal.", "Sentido no literal.")),
                 ("Poesía: 'cabellos son oro'", mc("«Tus cabellos son oro» es…",
                    ["literal", "metáfora", "rima"], "metáfora",
                    "Metáfora: cabello rubio como oro.", "Identificación figurada.")),
                 ("Poesía: viento llora", mc("«El viento llora» es…",
                    ["metáfora", "personificación", "hipérbole"], "personificación",
                    "El viento no llora: personificación.", "Da cualidades humanas.")),
             ]},
            {"orden": 3, "titulo": "El ritmo interno", "tipo": "practica",
             "contenido": (
                 "<h2>El ritmo interno</h2>"
                 "<p>El <b>ritmo</b> del poema no es solo la rima: es la alternancia de sílabas tónicas "
                 "y átonas, de pausas y acentos.</p>"
                 "<p>Un buen ritmo se «siente» al leer en voz alta.</p>"),
             "ejercicios": [
                 ("Poesía: ritmo", mc("El ritmo de un poema es…",
                    ["solo la rima", "la alternancia de sílabas y acentos", "el número de estrofas"],
                    "la alternancia de sílabas y acentos", "Ritmo = acentos y pausas.",
                    "Alternancia.")),
                 ("Poesía: rima vs ritmo", mc("Rima y ritmo son…",
                    ["lo mismo", "cosas distintas", "opuestas"],
                    "cosas distintas", "Rima: sonidos finales. Ritmo: cadencia.",
                    "Distintos.")),
                 ("Poesía: leer en voz alta", mc("El ritmo se percibe mejor…",
                    ["en silencio", "leyendo en voz alta", "traduciendo"],
                    "leyendo en voz alta", "En voz alta se escucha el ritmo.",
                    "Oralidad.")),
             ]},
        ],
    },
    {
        "orden": 2, "titulo": "Métrica avanzada",
        "descripcion": "Licencias poéticas, tipos de versos y estrofas clásicas.",
        "lecciones": [
            {"orden": 1, "titulo": "Licencias poéticas", "tipo": "teoria",
             "contenido": (
                 "<h2>Licencias poéticas</h2>"
                 "<p>Para cuadrar la métrica, el poeta usa <b>licencias</b>:</p><ul>"
                 "<li><b>Sinalefa</b>: unir dos sílabas (una vocal final + inicial). «Y_a-mor» = 2 sílabas.</li>"
                 "<li><b>Dialefa</b>: separar un diptongo. «Rü-i-do» = 3 sílabas.</li>"
                 "<li><b>Sinéresis</b>: unir dos vocales abiertas. «To_a-lla» = 2 sílabas.</li></ul>"),
             "ejercicios": [
                 ("Poesía: sinalefa", mc("La sinalefa…",
                    ["une dos sílabas", "separa un diptongo", "alarga el verso"],
                    "une dos sílabas", "Sinalefa: unir sílabas.", "Unión.")),
                 ("Poesía: dialefa", mc("La dialefa…",
                    ["une dos sílabas", "separa un diptongo", "cambia la rima"],
                    "separa un diptongo", "Dialefa: separar diptongo.", "Separación.")),
                 ("Poesía: licencia", mc("Las licencias poéticas sirven para…",
                    ["cambiar el tema", "ajustar la métrica", "cambiar el idioma"],
                    "ajustar la métrica", "Ajustan la métrica.", "Ajuste métrico.")),
             ]},
            {"orden": 2, "titulo": "Tipos de versos", "tipo": "teoria",
             "contenido": (
                 "<h2>Tipos de versos</h2>"
                 "<p>Según su número de sílabas:</p><ul>"
                 "<li><b>Arte menor</b> (2-8 sílabas): bisílabo, trisílabo, tetrasílabo, pentasílabo, "
                 "hexasílabo, heptasílabo, octosílabo.</li>"
                 "<li><b>Arte mayor</b> (9+): eneasílabo, decasílabo, endecasílabo, alejandrino (14).</li></ul>"),
             "ejercicios": [
                 ("Poesía: arte menor", mc("El arte menor tiene…",
                    ["2-8 sílabas", "9-14 sílabas", "más de 14"], "2-8 sílabas",
                    "Arte menor: 2-8.", "Pocas sílabas.")),
                 ("Poesía: alejandrino", mc("Un alejandrino tiene…",
                    ["8 sílabas", "11 sílabas", "14 sílabas"], "14 sílabas",
                    "Alejandrino = 14 sílabas.", "Catorce.")),
                 ("Poesía: endecasílabo", mc("Un endecasílabo tiene…",
                    ["8 sílabas", "11 sílabas", "14 sílabas"], "11 sílabas",
                    "Endecasílabo = 11.", "Once.")),
             ]},
            {"orden": 3, "titulo": "Estrofas clásicas", "tipo": "practica",
             "contenido": (
                 "<h2>Estrofas clásicas</h2>"
                 "<p>Algunas estrofas tradicionales:</p><ul>"
                 "<li><b>Cuarteto</b>: 4 versos endecasílabos (ABBA).</li>"
                 "<li><b>Terceto</b>: 3 versos endecasílabos (ABA).</li>"
                 "<li><b>Soneto</b>: 2 cuartetos + 2 tercetos.</li>"
                 "<li><b>Romance</b>: versos octosílabos con rima asonante en los pares.</li></ul>"),
             "ejercicios": [
                 ("Poesía: cuarteto", mc("Un cuarteto tiene…",
                    ["4 versos endecasílabos", "3 versos", "2 versos"], "4 versos endecasílabos",
                    "Cuarteto: 4 endecasílabos.", "Cuatro.")),
                 ("Poesía: soneto", mc("Un soneto tiene…",
                    ["14 versos", "10 versos", "8 versos"], "14 versos",
                    "Soneto = 14 versos.", "Catorce.")),
                 ("Poesía: romance", mc("El romance usa versos…",
                    ["endecasílabos", "octosílabos", "alejandrinos"], "octosílabos",
                    "Romance = octosílabos.", "Ocho.")),
             ]},
        ],
    },
    {
        "orden": 3, "titulo": "Formas poéticas",
        "descripcion": "Soneto, romance y copla, verso libre.",
        "lecciones": [
            {"orden": 1, "titulo": "El soneto", "tipo": "teoria",
             "contenido": (
                 "<h2>El soneto</h2>"
                 "<p>El <b>soneto</b> es una composición de <b>14 versos endecasílabos</b> distribuidos "
                 "en 2 cuartetos y 2 tercetos.</p>"
                 "<p>Rima típica: ABBA ABBA CDC DCD (varía en los tercetos).</p>"
                 "<p>Estructura: 2 cuartetos (planteamiento) + 2 tercetos (conclusión).</p>"),
             "ejercicios": [
                 ("Poesía: soneto versos", mc("El soneto tiene…",
                    ["10 versos", "14 versos", "8 versos"], "14 versos",
                    "Soneto = 14.", "Catorce.")),
                 ("Poesía: soneto partes", mc("El soneto se divide en…",
                    ["2 cuartetos + 2 tercetos", "4 cuartetos", "3 cuartetos"], 
                    "2 cuartetos + 2 tercetos", "2 cuartetos + 2 tercetos.",
                    "4 estrofas.")),
                 ("Poesía: soneto verso", mc("Los versos del soneto son…",
                    ["octosílabos", "endecasílabos", "alejandrinos"], "endecasílabos",
                    "Endecasílabos (11).", "Once.")),
             ]},
            {"orden": 2, "titulo": "Romance y copla", "tipo": "teoria",
             "contenido": (
                 "<h2>Romance y copla</h2>"
                 "<p><b>Romance</b>: serie de versos <b>octosílabos</b> con rima asonante en los "
                 "pares (los impares quedan libres).</p>"
                 "<p><b>Copla</b>: estrofa popular de 4 versos octosílabos con rima consonante "
                 "(ABAB o ABCB).</p>"
                 "<p>Ambas son formas de la poesía popular tradicional.</p>"),
             "ejercicios": [
                 ("Poesía: romance rima", mc("El romance tiene rima…",
                    ["consonante", "asonante en los pares", "libre"], 
                    "asonante en los pares", "Rima asonante en pares.",
                    "Pares asonantes.")),
                 ("Poesía: copla versos", mc("La copla tiene…",
                    ["3 versos", "4 versos", "5 versos"], "4 versos", "4 versos.",
                    "Cuatro.")),
                 ("Poesía: popular", mc("Romance y copla son formas…",
                    ["cultas", "populares", "experimentales"], "populares",
                    "Son poesía popular.", "Tradicional.")),
             ]},
            {"orden": 3, "titulo": "Verso libre", "tipo": "practica",
             "contenido": (
                 "<h2>Verso libre</h2>"
                 "<p>El <b>verso libre</b> no sigue métrica fija ni rima regular. Es poesía del s. XX "
                 "(vanguardias, poesía contemporánea).</p>"
                 "<p>Tiene ritmo, pero no un esquema fijo: el poeta organiza los versos según el "
                 "efecto que quiere crear.</p>"),
             "ejercicios": [
                 ("Poesía: verso libre", mc("El verso libre…",
                    ["tiene rima fija", "no tiene métrica ni rima fija", "es prosa"],
                    "no tiene métrica ni rima fija", "Libre = sin métrica fija.",
                    "Sin reglas.")),
                 ("Poesía: verso libre siglo", mc("El verso libre se populariza en…",
                    ["la Edad Media", "el s. XX", "el Renacimiento"], "el s. XX",
                    "s. XX (vanguardias).", "Moderno.")),
                 ("Poesía: verso libre ritmo", mc("El verso libre tiene…",
                    ["ritmo propio, no esquema fijo", "ritmo fijo", "ni ritmo ni rima"],
                    "ritmo propio, no esquema fijo", "Ritmo propio pero sin esquema fijo.",
                    "Libre pero rítmico.")),
             ]},
        ],
    },
    {
        "orden": 4, "titulo": "Análisis de poemas",
        "descripcion": "Cómo leer un poema, figuras en contexto, tema y forma.",
        "lecciones": [
            {"orden": 1, "titulo": "Cómo leer un poema", "tipo": "teoria",
             "contenido": (
                 "<h2>Cómo leer un poema</h2>"
                 "<p>Pasos para leer un poema:</p><ol>"
                 "<li>Leerlo completo sin parar (primera impresión).</li>"
                 "<li>Leer en voz alta (ritmo, sonoridad).</li>"
                 "<li>Identificar el <b>tema</b>: ¿de qué trata?</li>"
                 "<li>Analizar la <b>forma</b>: verso, rima, figuras.</li>"
                 "<li>Relacionar forma y contenido: ¿por qué así?</li></ol>"),
             "ejercicios": [
                 ("Poesía: primer paso", mc("Al leer un poema, el primer paso es…",
                    ["analizar la métrica", "leerlo completo sin parar", "contar sílabas"],
                    "leerlo completo sin parar", "Primero leerlo entero.",
                    "Primera lectura.")),
                 ("Poesía: tema", mc("El tema de un poema es…",
                    ["su forma", "de qué trata", "su rima"], "de qué trata",
                    "Tema = de qué trata.", "Asunto.")),
                 ("Poesía: forma", mc("La forma de un poema incluye…",
                    ["solo el tema", "verso, rima, figuras", "solo el título"],
                    "verso, rima, figuras", "Forma: verso, rima, figuras.",
                    "Estructura.")),
             ]},
            {"orden": 2, "titulo": "Figuras en contexto", "tipo": "teoria",
             "contenido": (
                 "<h2>Figuras en contexto</h2>"
                 "<p>Las figuras literarias no son adornos: <b>crean sentido</b>.</p>"
                 "<p>Al analizar un poema:</p><ul>"
                 "<li>Localiza la figura (¿metáfora, personificación, hipérbole?).</li>"
                 "<li>Explica qué aporta al significado.</li>"
                 "<li>Relaciona con el tema.</li></ul>"),
             "ejercicios": [
                 ("Poesía: figuras aportan", mc("Las figuras literarias aportan…",
                    ["solo sonido", "significado y sonido", "nada al tema"],
                    "significado y sonido", "Aportan ambos.", "Significado.")),
                 ("Poesía: analizar figura", mc("Al analizar una figura hay que…",
                    ["identificarla y explicar su aporte", "solo nombrarla", "ignorarla"],
                    "identificarla y explicar su aporte", "Identificar y explicar.",
                    "Nombrar + explicar.")),
                 ("Poesía: metáfora aporte", mc("«Tus ojos son dos luceros» aporta…",
                    ["oscuridad", "brillo y belleza", "tristeza"], "brillo y belleza",
                    "Luceros: brillo, belleza.", "Luz.")),
             ]},
            {"orden": 3, "titulo": "Tema y forma", "tipo": "practica",
             "contenido": (
                 "<h2>Tema y forma</h2>"
                 "<p>Un buen análisis relaciona <b>tema</b> y <b>forma</b>:</p>"
                 "<p>Ejemplo: si el poema trata de la fugacidad de la vida, ¿la métrica es rápida? "
                 "¿la rima es quebrada?</p>"
                 "<p>La forma refuerza el tema o lo contradice (también es significativo).</p>"),
             "ejercicios": [
                 ("Poesía: tema+forma", mc("Un buen análisis relaciona…",
                    ["solo tema", "solo forma", "tema y forma"], "tema y forma",
                    "Tema + forma.", "Ambos.")),
                 ("Poesía: forma refuerza", mc("La forma de un poema…",
                    ["puede reforzar el tema", "no tiene relación con el tema", "es lo único que importa"],
                    "puede reforzar el tema", "Forma refuerza tema.",
                    "Ayuda al tema.")),
                 ("Poesía: fugacidad", mc("Un poema sobre la fugacidad puede usar…",
                    ["métrica rápida", "métrica lenta", "cualquier métrica da igual"],
                    "métrica rápida", "Rápida refuerza lo pasajero.",
                    "Refuerzo formal.")),
             ]},
        ],
    },
]


PREGUNTAS_FINALES = [
    ("La denotación es…", ["el significado objetivo", "el significado subjetivo", "la rima"],
     "el significado objetivo"),
    ("«Tus cabellos son oro» es…", ["literal", "metáfora", "rima"], "metáfora"),
    ("La sinalefa…", ["une dos sílabas", "separa un diptongo", "alarga el verso"],
     "une dos sílabas"),
    ("El arte menor tiene…", ["2-8 sílabas", "9-14 sílabas", "más de 14"], "2-8 sílabas"),
    ("Un soneto tiene…", ["10 versos", "14 versos", "8 versos"], "14 versos"),
    ("El romance usa versos…", ["endecasílabos", "octosílabos", "alejandrinos"], "octosílabos"),
    ("El verso libre…", ["tiene rima fija", "no tiene métrica ni rima fija", "es prosa"],
     "no tiene métrica ni rima fija"),
    ("El tema de un poema es…", ["su forma", "de qué trata", "su rima"], "de qué trata"),
    ("Las figuras literarias aportan…", ["solo sonido", "significado y sonido", "nada al tema"],
     "significado y sonido"),
    ("Un buen análisis relaciona…", ["solo tema", "solo forma", "tema y forma"], "tema y forma"),
]


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== REWRITE POESÍA  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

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
                curso=curso, titulo="Evaluación final — Poesía",
                defaults={"descripcion": "Evaluación final del curso Poesía.",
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