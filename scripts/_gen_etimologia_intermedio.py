# scripts/_gen_etimologia_intermedio.py
# Reescribe Course 18 "Etimología" con contenido real.
# Idempotente. Dry-run por defecto.
# Uso: python scripts\_gen_etimologia_intermedio.py [--apply]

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

CURSO_ID = 18


def mc(enunciado, opciones, correcta, retro, pista):
    return {"enunciado": enunciado, "opciones": opciones, "respuesta_correcta": correcta,
            "retroalimentacion_adaptativa": retro, "pista": pista}


MODULOS = [
    {
        "orden": 1, "titulo": "El origen de las palabras",
        "descripcion": "Qué es la etimología, latinismos y patrimoniales.",
        "lecciones": [
            {"orden": 1, "titulo": "¿Qué es la etimología?", "tipo": "teoria",
             "contenido": (
                 "<h2>¿Qué es la etimología?</h2>"
                 "<p>La <b>etimología</b> estudia el origen y la evolución de las palabras.</p>"
                 "<p>Busca de dónde viene cada palabra y cómo ha cambiado de forma y significado a lo "
                 "largo del tiempo.</p>"
                 "<p>Ejemplo: 'padre' viene del latín <i>patrem</i>; 'hijo' del latín <i>filium</i>.</p>"),
             "ejercicios": [
                 ("Etimología: qué es", mc("La etimología estudia…",
                    ["la sintaxis", "el origen de las palabras", "la ortografía"],
                    "el origen de las palabras", "Origen de las palabras.", "Origen.")),
                 ("Etimología: origen latino", mc("La palabra 'padre' viene del…",
                    ["griego", "latín", "árabe"], "latín",
                    "'Padre' viene del latín <i>patrem</i>.", "Lengua madre del castellano.")),
                 ("Etimología: qué busca", mc("La etimología busca…",
                    ["el significado actual", "de dónde viene cada palabra", "la pronunciación"],
                    "de dónde viene cada palabra", "Busca el origen.", "Origen.")),
             ]},
            {"orden": 2, "titulo": "Latinismos y cultismos", "tipo": "teoria",
             "contenido": (
                 "<h2>Latinismos y cultismos</h2>"
                 "<p><b>Latinismos</b>: palabras o expresiones que se mantienen en latín sin adaptar. "
                 "Ej: <i>curriculum vitae, a priori, grosso modo</i>.</p>"
                 "<p><b>Cultismos</b>: palabras que vienen del latín pero se incorporaron tardíamente, "
                 "sin la evolución normal. Ej: <i>oculista</i> (del latín <i>oculus</i>), "
                 "<i>fraternal</i>.</p>"),
             "ejercicios": [
                 ("Etimología: latinismo", mc("Un latinismo es…",
                    ["una palabra que evolucionó del latín", "una expresión que se mantiene en latín",
                     "una palabra árabe"], "una expresión que se mantiene en latín",
                    "Se mantiene en latín: <i>a priori</i>.", "Sin adaptar.")),
                 ("Etimología: cultismo", mc("Un cultismo es una palabra que…",
                    ["evolucionó normalmente", "se incorporó tardíamente sin evolución",
                     "viene del griego"], "se incorporó tardíamente sin evolución",
                    "Cultismo: sin evolución popular.", "Tardía.")),
                 ("Etimología: ejemplo latinismo", mc("«Curriculum vitae» es un…",
                    ["cultismo", "latinismo", "arabismo"], "latinismo",
                    "Se mantiene en latín: latinismo.", "Latín sin adaptar.")),
             ]},
            {"orden": 3, "titulo": "Palabras patrimoniales", "tipo": "practica",
             "contenido": (
                 "<h2>Palabras patrimoniales</h2>"
                 "<p>Las <b>palabras patrimoniales</b> son las que han evolucionado del latín al "
                 "castellano siguiendo las leyes fonéticas normales.</p>"
                 "<p>Ejemplo: del latín <i>oculum</i> → castellano <b>ojo</b>; del latín <i>factum</i> "
                 "→ <b>hecho</b>.</p>"
                 "<p>Son las palabras más antiguas y estables del idioma.</p>"),
             "ejercicios": [
                 ("Etimología: patrimonial", mc("Una palabra patrimonial es la que…",
                    ["viene del griego", "evolucionó del latín al castellano", "es un préstamo"],
                    "evolucionó del latín al castellano", "Evolución normal del latín.",
                    "Latín → castellano.")),
                 ("Etimología: 'ojo'", mc("«Ojo» viene del latín…",
                    ["oculus", "occhio", "ojo"], "oculus",
                    "Del latín <i>oculum</i> → ojo.", "Latín.")),
                 ("Etimología: 'hecho'", mc("«Hecho» viene del latín…",
                    ["factum", "hecho", "fecho"], "factum",
                    "Del latín <i>factum</i> → hecho.", "Latín.")),
             ]},
        ],
    },
    {
        "orden": 2, "titulo": "Del latín al castellano",
        "descripcion": "Evolución fonética, semántica y dobletes.",
        "lecciones": [
            {"orden": 1, "titulo": "Evolución fonética", "tipo": "teoria",
             "contenido": (
                 "<h2>Evolución fonética</h2>"
                 "<p>Las palabras cambian de sonido al pasar del latín al castellano:</p><ul>"
                 "<li><b>F- inicial</b> → h- muda: <i>facere</i> → hacer, <i>filium</i> → hijo.</li>"
                 "<li><b>-CT-</b> → -ch-: <i>factum</i> → hecho, <i>noctem</i> → noche.</li>"
                 "<li><b>-CUL-</b> → -j-: <i>oculum</i> → ojo, <i>speculum</i> → espejo.</li></ul>"),
             "ejercicios": [
                 ("Etimología: F- → h", mc("La F- inicial latina suele dar en castellano…",
                    ["f", "h muda", "p"], "h muda", "F- → h-: <i>facere</i> → hacer.",
                    "Letra muda.")),
                 ("Etimología: -CT- → -ch", mc("El grupo -CT- latino da en castellano…",
                    ["-ct-", "-ch-", "-it-"], "-ch-", "-CT- → -ch-: <i>noctem</i> → noche.",
                    "Sonido 'ch'.")),
                 ("Etimología: 'noche'", mc("«Noche» viene del latín…",
                    ["noctem", "nocte", "noch"], "noctem",
                    "Del latín <i>noctem</i>.", "Latín.")),
             ]},
            {"orden": 2, "titulo": "Evolución semántica", "tipo": "teoria",
             "contenido": (
                 "<h2>Evolución semántica</h2>"
                 "<p>Las palabras también cambian de significado:</p><ul>"
                 "<li><b>Ampliación</b>: el significado se extiende. <i>Vaso</i>: del latín "
                 "<i>vasum</i> (recipiente) → cualquier recipiente.</li>"
                 "<li><b>Restricción</b>: se especializa. <i>Veneno</i>: del latín <i>venenum</i> "
                 "(medicamento) → sustancia tóxica.</li>"
                 "<li><b>Cambio</b>: significado completamente distinto.</li></ul>"),
             "ejercicios": [
                 ("Etimología: ampliación", mc("La ampliación semántica es cuando…",
                    ["el significado se reduce", "el significado se extiende", "el significado no cambia"],
                    "el significado se extiende", "El significado se amplía.", "Más amplio.")),
                 ("Etimología: restricción", mc("La restricción semántica es cuando…",
                    ["el significado se extiende", "el significado se especializa", "no cambia"],
                    "el significado se especializa", "Se especializa.", "Más estrecho.")),
                 ("Etimología: 'veneno'", mc("«Veneno» en latín <i>venenum</i> significaba…",
                    ["veneno", "medicamento", "alimento"], "medicamento",
                    "<i>Venenum</i>: medicamento → tóxico (restricción).",
                    "Antes era remedio.")),
             ]},
            {"orden": 3, "titulo": "Dobletes", "tipo": "practica",
             "contenido": (
                 "<h2>Dobletes</h2>"
                 "<p>Un <b>doblete</b> ocurre cuando una misma palabra latina da dos palabras en "
                 "castellano:</p><ul>"
                 "<li>Una <b>patrimonial</b> (evolución popular).</li>"
                 "<li>Una <b>cultismo</b> (incorporación tardía).</li></ul>"
                 "<p>Ejemplo: <i>oculum</i> → <b>ojo</b> (patrimonial) y <b>óculo</b> (cultismo).</p>"),
             "ejercicios": [
                 ("Etimología: doblete", mc("Un doblete es…",
                    ["dos palabras sin relación", "dos palabras del mismo origen latino",
                     "dos idiomas"], "dos palabras del mismo origen latino",
                    "Mismo origen, dos formas.", "Dos formas.")),
                 ("Etimología: 'ojo'/'óculo'", mc("«Ojo» y «óculo» vienen ambas de…",
                    ["griego", "latín <i>oculum</i>", "árabe"], "latín <i>oculum</i>",
                    "Ambas del latín <i>oculum</i>.", "Doblete.")),
                 ("Etimología: patrimonial/cultismo", mc("Un doblete suele tener una forma patrimonial y otra…",
                    ["griega", "árabe", "culta"], "culta",
                    "Patrimonial + culta.", "Dos formas.")),
             ]},
        ],
    },
    {
        "orden": 3, "titulo": "Préstamos y calcos",
        "descripcion": "Arabismos, galicismos, anglicismos y americanismos.",
        "lecciones": [
            {"orden": 1, "titulo": "Arabismos", "tipo": "teoria",
             "contenido": (
                 "<h2>Arabismos</h2>"
                 "<p>Los <b>arabismos</b> son palabras que el castellano tomó del árabe durante los "
                 "ocho siglos de presencia musulmana en la península (711-1492).</p>"
                 "<p>Ejemplos: <i>álgebra, alcohol, azúcar, aceite, aceituna, almohada, alfombra, "
                 "ajedrez, ojalá</i>.</p>"
                 "<p>Muchos empiezan por a- o al- (artículo árabe).</p>"),
             "ejercicios": [
                 ("Etimología: arabismo", mc("Un arabismo es una palabra que viene del…",
                    ["latín", "griego", "árabe"], "árabe", "Del árabe.", "Árabe.")),
                 ("Etimología: 'azúcar'", mc("«Azúcar» es un…",
                    ["latinismo", "arabismo", "anglicismo"], "arabismo", "Del árabe.", "Árabe.")),
                 ("Etimología: prefijo al-", mc("Muchos arabismos empiezan por…",
                    ["al- o a-", "des-", "re-"], "al- o a-", "Artículo árabe.",
                    "Con 'al-'.")),
             ]},
            {"orden": 2, "titulo": "Galicismos y anglicismos", "tipo": "teoria",
             "contenido": (
                 "<h2>Galicismos y anglicismos</h2>"
                 "<p><b>Galicismos</b> (del francés): <i>hotel, restaurante, menú, champán, "
                 "bulevar, chofer</i>.</p>"
                 "<p><b>Anglicismos</b> (del inglés): <i>internet, fútbol, cóctel, champú, "
                 "clic, blog, email</i>.</p>"
                 "<p>Muchos se adaptan al castellano en pronunciación y ortografía.</p>"),
             "ejercicios": [
                 ("Etimología: galicismo", mc("Un galicismo es una palabra que viene del…",
                    ["inglés", "francés", "italiano"], "francés", "Del francés.", "Francia.")),
                 ("Etimología: anglicismo", mc("Un anglicismo es una palabra que viene del…",
                    ["inglés", "francés", "alemán"], "inglés", "Del inglés.", "Inglaterra.")),
                 ("Etimología: 'fútbol'", mc("«Fútbol» es un…",
                    ["galicismo", "anglicismo", "arabismo"], "anglicismo", "Del inglés football.",
                    "Inglés.")),
             ]},
            {"orden": 3, "titulo": "Americanismos e indigenismos", "tipo": "practica",
             "contenido": (
                 "<h2>Americanismos e indigenismos</h2>"
                 "<p><b>Indigenismos</b>: palabras de lenguas originarias de América: "
                 "<i>chocolate</i> (náhuatl), <i>tomate</i> (náhuatl), <i>patata</i> (taíno), "
                 "<i>maíz</i> (taíno), <i>canoa</i> (taíno), <i>llama</i> (quechua).</p>"
                 "<p><b>Americanismos</b>: palabras nacidas en América hispana: <i>gaucho, "
                 "mate, pollera, morocho</i>.</p>"),
             "ejercicios": [
                 ("Etimología: indigenismo", mc("Un indigenismo es una palabra de…",
                    ["lenguas americanas", "latín", "árabe"], "lenguas americanas",
                    "De lenguas americanas.", "América.")),
                 ("Etimología: 'chocolate'", mc("«Chocolate» viene del…",
                    ["náhuatl", "latín", "inglés"], "náhuatl", "Del náhuatl.",
                    "Lengua azteca.")),
                 ("Etimología: 'canoa'", mc("«Canoa» es un indigenismo de origen…",
                    ["taíno", "quechua", "náhuatl"], "taíno", "Del taíno.",
                    "Caribe.")),
             ]},
        ],
    },
    {
        "orden": 4, "titulo": "Familias y raíces",
        "descripcion": "Raíces griegas, latinas y formación.",
        "lecciones": [
            {"orden": 1, "titulo": "Raíces griegas", "tipo": "teoria",
             "contenido": (
                 "<h2>Raíces griegas</h2>"
                 "<p>Muchas palabras cultas (científicas, técnicas) vienen del griego:</p><ul>"
                 "<li><i>bio-</i> (vida): biología, biografía.</li>"
                 "<li><i>geo-</i> (tierra): geografía, geología.</li>"
                 "<li><i>tele-</i> (lejos): teléfono, televisión.</li>"
                 "<li><i>foto-</i> (luz): fotografía, fotosíntesis.</li>"
                 "<li><i>-logía</i> (estudio): biología, psicología.</li></ul>"),
             "ejercicios": [
                 ("Etimología: bio-", mc("La raíz griega <i>bio-</i> significa…",
                    ["tierra", "vida", "luz"], "vida", "<i>Bio-</i> = vida.",
                    "Vida.")),
                 ("Etimología: geo-", mc("La raíz griega <i>geo-</i> significa…",
                    ["tierra", "vida", "agua"], "tierra", "<i>Geo-</i> = tierra.",
                    "Tierra.")),
                 ("Etimología: -logía", mc("El sufijo <i>-logía</i> significa…",
                    ["vida", "estudio", "tierra"], "estudio", "<i>-logía</i> = estudio.",
                    "Estudio de.")),
             ]},
            {"orden": 2, "titulo": "Raíces latinas", "tipo": "teoria",
             "contenido": (
                 "<h2>Raíces latinas</h2>"
                 "<p>También hay raíces latinas en palabras cultas:</p><ul>"
                 "<li><i>agro-</i> (campo): agricultura, agronomía.</li>"
                 "<li><i>pater-/patr-</i> (padre): paternidad, patria, patrimonio.</li>"
                 "<li><i>mater-/matr-</i> (madre): maternidad, matrícula.</li>"
                 "<li><i>manu-</i> (mano): manual, manuscrito.</li>"
                 "<li><i>ped-</i> (pie): pedal, pedestre.</li></ul>"),
             "ejercicios": [
                 ("Etimología: agro-", mc("La raíz latina <i>agro-</i> significa…",
                    ["ciudad", "campo", "tierra"], "campo", "<i>Agro-</i> = campo.",
                    "Campo.")),
                 ("Etimología: manu-", mc("La raíz latina <i>manu-</i> significa…",
                    ["mano", "pie", "ojo"], "mano", "<i>Manu-</i> = mano.",
                    "Mano.")),
                 ("Etimología: ped-", mc("La raíz latina <i>ped-</i> significa…",
                    ["mano", "pie", "cabeza"], "pie", "<i>Ped-</i> = pie.",
                    "Pie.")),
             ]},
            {"orden": 3, "titulo": "Formación de palabras", "tipo": "practica",
             "contenido": (
                 "<h2>Formación de palabras</h2>"
                 "<p>Con raíces y afijos se forman palabras nuevas:</p><ul>"
                 "<li><b>Prefijo</b> + raíz: <i>tele-visión, bio-grafía</i>.</li>"
                 "<li>Raíz + <b>sufijo</b>: <i>biolog-ía, geólog-o</i>.</li>"
                 "<li>Prefijo + raíz + sufijo: <i>tele-fon-ía</i>.</li></ul>"),
             "ejercicios": [
                 ("Etimología: prefijo", mc("En 'televisión', 'tele-' es…",
                    ["raíz", "prefijo", "sufijo"], "prefijo", "'Tele-' = prefijo.",
                    "Al inicio.")),
                 ("Etimología: sufijo", mc("En 'biología', '-logía' es…",
                    ["raíz", "prefijo", "sufijo"], "sufijo", "'-logía' = sufijo.",
                    "Al final.")),
                 ("Etimología: combinación", mc("'Teléfono' combina…",
                    ["prefijo + raíz + sufijo", "solo raíz", "solo sufijo"],
                    "prefijo + raíz + sufijo", "'Tele-' + '-fono'.", "Combinación.")),
             ]},
        ],
    },
]


PREGUNTAS_FINALES = [
    ("La etimología estudia…", ["la sintaxis", "el origen de las palabras", "la ortografía"],
     "el origen de las palabras"),
    ("La palabra 'padre' viene del…", ["griego", "latín", "árabe"], "latín"),
    ("Un latinismo es…",
     ["una palabra que evolucionó del latín", "una expresión que se mantiene en latín", "una palabra árabe"],
     "una expresión que se mantiene en latín"),
    ("La F- inicial latina suele dar en castellano…", ["f", "h muda", "p"], "h muda"),
    ("El grupo -CT- latino da en castellano…", ["-ct-", "-ch-", "-it-"], "-ch-"),
    ("Un doblete es…",
     ["dos palabras sin relación", "dos palabras del mismo origen latino", "dos idiomas"],
     "dos palabras del mismo origen latino"),
    ("Un arabismo es una palabra que viene del…", ["latín", "griego", "árabe"], "árabe"),
    ("Un anglicismo es una palabra que viene del…", ["inglés", "francés", "alemán"], "inglés"),
    ("La raíz griega <i>bio-</i> significa…", ["tierra", "vida", "luz"], "vida"),
    ("La raíz latina <i>manu-</i> significa…", ["mano", "pie", "ojo"], "mano"),
]


def run():
    aplicar = "--apply" in sys.argv
    print(f"=== REWRITE ETIMOLOGÍA  ({'APLICAR' if aplicar else 'DRY-RUN'}) ===\n")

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
                curso=curso, titulo="Evaluación final — Etimología",
                defaults={"descripcion": "Evaluación final del curso Etimología.",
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