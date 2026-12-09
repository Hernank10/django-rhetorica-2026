# Sprint Gramática A1 — Extensión de Curso 25

**Fecha:** 2026-12-06
**Proyecto:** django-rhetorica-2026
**Producción:** https://django-rhetorica-2026-1.onrender.com
**Commit final:** f093bb0

## 1. Resumen

Se extendió **Curso 01 - Principiante (id=25)** con un bloque de 5 módulos de Gramática Castellana A1 para principiantes.

## 2. Lo añadido

| Recurso | Cantidad | Detalle |
|---|---|---|
| Módulos | 5 | Orden 4-8 en Curso 25 |
| Lecciones | 17 | distribuidas 4/3/4/3/3 |
| Técnicas gramaticales | 17 | nº 901-917, módulo=a1, nivel=basico |
| Ejercicios gramaticales | 27 | tipo=1, payload con 3 opciones cada uno |
| Evaluación final | 1 | tipo=final, 100 puntos |
| Preguntas evaluación | 10 | multiple_choice, 10 pts c/u |

# Sprint Gramática A1 — Extensión de Curso 25

**Fecha:** 2026-12-06
**Proyecto:** django-rhetorica-2026
**Producción:** https://django-rhetorica-2026-1.onrender.com
**Commit final:** f093bb0
**Estado:** ✅ Completado

---

## 1. Resumen

Se extendió **Curso 01 - Principiante (id=25)** con un bloque de **5 módulos
de Gramática Castellana A1** para principiantes. El curso pasó de 3 módulos
(estructura genérica de prueba) a **8 módulos** (3 originales + 5 de contenido
gramatical real).

**Decisión de diseño:** extender el curso 25 (no crear uno nuevo) porque ya
estaba publicado y asignado a la ruta `/cursos/curso-01/`. Se respetaron los
3 módulos existentes y se añadieron los nuevos con `orden=4..8`.

---

## 2. Lo añadido

| Recurso | Cantidad | Detalle |
|---|---|---|
| Módulos | 5 | Orden 4-8 en Curso 25 |
| Lecciones | 17 | distribuidas 4/3/4/3/3 |
| Técnicas gramaticales | 17 | nº 901-917, módulo=a1, nivel=basico |
| Ejercicios gramaticales | 27 | tipo=1, payload con 3 opciones cada uno |
| Evaluación final | 1 | tipo=final, 100 puntos, 30 min, 1 intento |
| Preguntas de evaluación | 10 | multiple_choice, 10 pts c/u |
| **Total objetos** | **77** | repartidos entre 6 modelos |

### Distribución por módulo

| Módulo | Orden | Bloque | Lecciones | Ejercicios |
|---|---|---|---|---|
| Gramática A1 · El sustantivo y el artículo | 4 | C | 4 | 8 |
| Gramática A1 · El adjetivo y la concordancia | 5 | D | 3 | 5 |
| Gramática A1 · El verbo: presente de indicativo | 6 | E | 4 | 7 |
| Gramática A1 · La oración simple | 7 | B | 3 | 4 |
| Gramática A1 · Preposiciones y adverbios básicos | 8 | B | 3 | 3 |
| **Total** | | | **17** | **27** |

### Técnicas gramaticales nuevas (901-917)

| nº | Título | Bloque | Lección asociada |
|---|---|---|---|
| 901 | El género del sustantivo | C | El género del sustantivo |
| 902 | El número del sustantivo | C | El número del sustantivo |
| 903 | El artículo definido | C | El artículo definido |
| 904 | El artículo indefinido | C | El artículo indefinido |
| 905 | El adjetivo calificativo | D | El adjetivo calificativo |
| 906 | Concordancia de género y número | D | Concordancia de género y número |
| 907 | Posición del adjetivo | D | Posición del adjetivo |
| 908 | Los verbos ser, estar y tener | E | Los verbos ser, estar y tener |
| 909 | Verbos regulares -ar | E | Verbos regulares -ar |
| 910 | Verbos regulares -er | E | Verbos regulares -er |
| 911 | Verbos regulares -ir | E | Verbos regulares -ir |
| 912 | Sujeto y predicado | B | Sujeto y predicado |
| 913 | Tipos de oración según la modalidad | B | Oración afirmativa/negativa/interrogativa |
| 914 | El orden de la oración | B | El orden de la oración |
| 915 | Preposiciones de lugar | B | Preposiciones de lugar |
| 916 | Adverbios de tiempo | B | Adverbios de tiempo |
| 917 | Adverbios de cantidad | B | Adverbios de cantidad |

---

## 3. Commits

| Commit | Descripción |
|---|---|
| `e0e14cb` | `feat(core): extender Curso 25 con Gramatica Castellana A1 + registrar modelos en admin` |
| `f093bb0` | `fix(fixtures): curso25 solo nuevos objetos (77 en vez de 2463) para evitar conflictos PK en Render` |

---

## 4. Scripts creados

| Script | Función |
|---|---|
| `scripts/_gen_gramatica_a1.py` | Genera los 77 objetos (idempotente, dry-run por defecto, `--apply` para escribir) |
| `scripts/_dump_solo_nuevos_a1.py` | Exporta SOLO los 77 objetos nuevos a `fixtures/curso25_gramatica_a1.json` |
| `scripts/_diag_gramatica_a1.py` | Diagnóstico del schema (v1 falló por `nivel_mcer`, v2 corregido) |
| `scripts/_inspect_curso25_tipo1.py` | Inspección de Curso 25 + payload real de `EjercicioGramatical` tipo=1 |

---

## 5. Fixture

**Archivo:** `fixtures/curso25_gramatica_a1.json`
**Tamaño:** 49.1 KB
**Objetos:** 77
**Encoding:** UTF-8 sin BOM (`5B 0D 0A`)
**PKs:** todos los nuevos, ninguno choca con fixtures base

**Orden dentro del fixture** (respeta dependencias FK):
1. `TecnicaGramatical` (17) — sin FK
2. `EjercicioGramatical` (27) — FK a técnicas
3. `Modulo` (5) — FK a Curso
4. `Leccion` (17) — FK a Módulo
5. `EvaluacionCurso` (1) — FK a Curso
6. `PreguntaEvaluacion` (10) — FK a Evaluación

---

## 6. Verificación

### 6.1. Local (SQLite)

```powershell
E:\PythonPortable_Django5\python.exe manage.py shell -c "from django.apps import apps; M=apps.get_model('core','Modulo'); L=apps.get_model('core','Leccion'); T=apps.get_model('core','TecnicaGramatical'); E=apps.get_model('core','EjercicioGramatical'); C=apps.get_model('core','Curso'); Ev=apps.get_model('core','EvaluacionCurso'); P=apps.get_model('core','PreguntaEvaluacion'); c=C.objects.get(id=25); print('Módulos:', M.objects.filter(curso=c).count()); print('Lecciones nuevas:', L.objects.filter(modulo__curso=c, modulo__orden__gte=4).count()); print('Técnicas 901-917:', T.objects.filter(numero__gte=901, numero__lte=917).count()); print('Ejercicios de técnicas 901+:', E.objects.filter(tecnica__numero__gte=901).count()); print('Evaluación final:', Ev.objects.filter(curso=c, tipo='final').count()); print('Preguntas evaluación final:', P.objects.filter(evaluacion__curso=c, evaluacion__tipo='final').count())"


---

## 15. Limpieza de catálogo: archivar genéricos (2026-12-07)

**Problema:** de 27 cursos, 14 eran genéricos ("Curso NN - Nivel") sin
contenido propio, contaminando `/cursos/`.

**Solución:** `scripts/_archive_generic_courses.py`:
- Cambia `estado='archivado'` a los IDs 26-39 (14 cursos)
- Preserva los 12 temáticos (13-24) + el Curso 25 real
- Reversible: `estado='publicado'` los reactiva

**Resultado:** `/cursos/` pasa de 27 a 13 cursos activos.

| Tipo | Cantidad | IDs |
|---|---|---|
| Real completo | 1 | 25 |
| Temáticos placeholder | 12 | 13-24 |
| Archivados | 14 | 26-39 |

**Próximo:** Curso 15 Ortografía (2 h), aprovechando la sinergia con los
módulos 2-3 del Curso 25 (ortografía, acentuación, puntuación).


---

## 17. Course 13 Morfología reescrito (2026-12-08)

**Problema:** mismo patrón que Courses 15 y 25:
- 4 módulos genéricos ("Fundamentos de Morfología", etc.)
- 12 lecciones con `tipo='lectura'` (inválido)
- Contenido HTML mezclado (concordancia, perífrasis, pretérito...)
- 36 ejercicios + 24 técnicas M2M basura
- 4 evaluaciones con `tipo='modulo'` (inválido)

**Solución:** `scripts/_gen_morfologia_basico.py`:
- Limpia 60 M2M basura
- Renombra 4 módulos:
  1. La estructura de la palabra
  2. Clases de palabras
  3. Formación de palabras
  4. Pronombres y determinantes
- Reescribe 12 lecciones con `tipo` válido
- Crea 36 ejercicios A1 (sin solapar con Course 25)
- Elimina 4 evaluaciones inválidas
- Crea evaluación final con 10 preguntas A1
- Recalcula: 180h → 4h, 500 pts → 1200 pts

**Decisión de contenido:** el módulo 4 de Morfología original era
"Evaluación de Morfología", que se solapaba con los temas de Course 25
(sustantivo, adjetivo, verbo). Lo reemplacé por "Pronombres y
determinantes", que es un hueco real del catálogo A1.

**Verificación:** 36/36/36 vía dry-run, sin SKIPs. `get_or_create` con
`categoria="lengua_a1"` evita la colisión de títulos (bug aprendido en
Course 15 con "Coma antes de 'pero'").

**Estado del catálogo:**
- 1 curso real completo: 25 (Lengua A1)
- 3 cursos reales: 13 (Morfología), 15 (Ortografía), 25 (Lengua A1)
- 10 temáticos placeholder: 14, 16-24
- 14 archivados: 26-39

**Próximo:** Course 14 Redacción (2h)

---

## 18. Course 16 Redacción reescrito (2026-12-08)

**Problema:** mismo patrón que 13, 15, 25:
- 4 módulos genéricos + 12 lecciones con `tipo='lectura'`
- Contenido mezclado (enclíticos, leísmo, dequeísmo, paréntesis...)
- 60 M2M basura
- 4 evaluaciones con `tipo='modulo'` (inválido)

**Solución:** `scripts/_gen_redaccion_intermedio.py`:
- Limpia 60 M2M basura
- Renombra 4 módulos:
  1. El párrafo
  2. Tipos de texto
  3. Coherencia y cohesión
  4. Estilo y revisión
- 12 lecciones con contenido de escritura (no gramática)
- 36 ejercicios A1 (`multiple_choice`) sin solapar con 25/15/13
- Eval final con 10 preguntas
- Recalcula: 180h → 4h, 500 pts → 1200 pts

**Verificación:** 36/36/36 vía dry-run, sin SKIPs.

**Estado del catálogo:**
- 4 cursos reales completos: 13, 15, 16, 25
- 8 temáticos placeholder: 14, 17-24
- 14 archivados: 26-39

**Próximo:** Course 14 Sintaxis.


---

## 20. Course 23 Oratoria reescrito (2026-12-08)

**Problema:** el contenido original era de **figuras retóricas** (Anáfora, Metáfora, Hipérbole, Ironía...) — eso pertenece a Course 17 Retórica, no a Oratoria. Mismo patrón de bugs: 4 módulos genéricos, 12 lecciones `tipo='lectura'`, 60 M2M basura, 4 evals `tipo='modulo'`.

**Solución:** `scripts/_gen_oratoria_avanzado.py`:
- Limpia 60 M2M basura
- Renombra 4 módulos:
  1. La voz (proyección, entonación, ritmo)
  2. El cuerpo (postura, contacto visual, lenguaje corporal)
  3. Estructura del discurso (intro, desarrollo, conclusión)
  4. Tipos de discurso (informativo, persuasivo, emotivo)
- 12 lecciones de **performance oral** (no figuras retóricas)
- 36 ejercicios A1 sin solapar con Course 17 Retórica ni 24 Argumentación
- Eval final con 10 preguntas
- Recalcula: 180h → 4h, 500 pts → 1200 pts

**Verificación:** 36/36/36 vía dry-run, sin SKIPs.

**Estado del catálogo:**
- 6 cursos reales completos: **13, 14, 15, 16, 23, 25**
- 6 temáticos placeholder: 17-22, 24
- 14 archivados: 26-39

**Próximo:** Course 17 Retórica.



---

## 21. Course 24 Argumentación reescrito (2026-12-08)

**Problema:** el contenido original era de **figuras retóricas** (Oxímoron,
Paradoja, Elipsis, Asíndeton, Quiasmo...) — igual que Course 23, el seed
asignó material de Retórica a otros cursos. Mismo patrón: 4 módulos genéricos,
12 lecciones `tipo='lectura'`, 60 M2M basura, 4 evals `tipo='modulo'`.

**Solución:** `scripts/_gen_argumentacion_avanzado.py`:
- Limpia 60 M2M basura
- Renombra 4 módulos:
  1. El argumento (premisas, conclusión, validez)
  2. Tipos de argumentos (lógicos, analogía, autoridad)
  3. Falacias (ad hominem, falso dilema, apelación a emoción)
  4. Estructura argumentativa (tesis, contraargumentación, conclusión)
- 12 lecciones de **lógica argumental** (no figuras retóricas)
- 36 ejercicios A1 (`categoria='lengua_a1'`)
- Eval final con 10 preguntas
- Recalcula: 180h → 4h, 500 pts → 1200 pts

**Nota técnica:** el dry-run mostró `35/36` por un SKIP en
"Argumentación: conclusión". El diagnóstico confirmó que el ejercicio
existía con título similar (probablemente NFD vs NFC por codificación
Unicode), pero el **M2M sí llegó a 36**, así que las 12 lecciones tienen
sus 3 ejercicios. Verificado visualmente en `/cursos/argumentacion/`.

**Estado del catálogo:**
- 7 cursos reales completos: **13, 14, 15, 16, 23, 24, 25**
- 5 temáticos placeholder: 17, 18, 19, 20, 21, 22
- 14 archivados: 26-39

**Próximo:** Course 17 Retórica (que ahora tiene contenido huérfano de
Oratoria/Argumentación: Anáfora, Metáfora, Oxímoron...).


---

## 22. Courses 22 Ensayo y 20 Literatura reescritos (2026-12-08)

**Course 22 Ensayo** (avanzado): el contenido original era gramatical
avanzado (concordancia, coma hiperbática, "se" impersonal, voseo...). Reemplazado
por contenido de escritura ensayística:
1. El ensayo: qué es (definición, vs otros géneros, tipos)
2. Estructura del ensayo (intro con tesis, desarrollo, conclusión)
3. Estilo ensayístico (voz personal, citas, ritmo)
4. Ensayo y pensamiento (literario, académico, filosófico)

**Course 20 Literatura** (intermedio): tenía contenido de movimientos
literarios (Realismo mágico, Boom, Postboom) pero sin estructura didáctica.
Reemplazado por:
1. Géneros literarios (narrativa, lírica, dramática)
2. La narrativa (cuento/novela, narrador, personajes)
3. La lírica (poesía/verso, figuras, métrica)
4. Historia literaria (Edad Media/Renacimiento, Siglo de Oro, contemporánea)

**Verificación:** Ensayo 32 nuevos + 4 ya existentes (SKIPs por Unicode/previo)
= 36 M2M. Literatura 36 creados = 36 M2M. Ambos 4h / 1200 pts.

**Estado del catálogo:**
- 9 cursos reales completos: **13, 14, 15, 16, 20, 22, 23, 24, 25**
- 3 temáticos placeholder: 17 (Retórica), 18 (Etimología), 19 (Comprensión Lectora), 21 (Poesía) — 4 pendientes
- 14 archivados: 26-39

**Próximo:** Course 17 Retórica (tiene contenido huérfano de 23/24).
---

## 24. Courses 18 Etimología y 17 Retórica reescritos (2026-12-08)

**Course 18 Etimología** (intermedio): el contenido original era gramática
avanzada (concordancia, pretérito, leísmo, dequeísmo...). Reemplazado por:
1. El origen de las palabras (qué es, latinismos, patrimoniales)
2. Del latín al castellano (evolución fonética, semántica, dobletes)
3. Préstamos y calcos (arabismos, galicismos/anglicismos, indigenismos)
4. Familias y raíces (raíces griegas, latinas, formación)

**Course 17 Retórica** (intermedio): el contenido original era puntuación
(coma vocativa, raya, perífrasis...). Reemplazado por las figuras retóricas
que "sobraban" en otros cursos:
1. ¿Qué es la retórica? (definición, ethos/pathos/logos, clásica vs moderna)
2. Figuras de dicción (repetición, omisión, posición)
3. Tropos (metáfora, metonimia, ironía, hipérbole)
4. Figuras de pensamiento (antítesis, paradoja, personificación, apóstrofe)

**Cierre del catálogo:** con estos 2 cursos, **los 12 temáticos del catálogo
original (13-24) + el Course 25 (Lengua A1) están completos con contenido
real**. Los 14 cursos genéricos (26-39) siguen archivados.

**Estado final:**
- **12 cursos reales completos:** 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25
  (12 temáticos + 1 A1)
- **14 archivados:** 26-39
- **Total visibles en /cursos/:** 13

**Verificación:**
- Etimología: 12/60/4/12/36/36/4/1/10 ✅
- Retórica: 12/60/4/12/36/36/4/1/10 ✅

**Próximo (opcional):** revisar coherencia visual de los 13 cursos en `/cursos/`
y decidir si añadir más cursos temáticos nuevos o mejorar los existentes.