# Guía: Añadir un nuevo tipo de contenido a Rhetorica+

**Para:** Administradores y profesores de Lengua Castellana
**Proyecto:** django-rhetorica-2026
**Entorno de producción:** https://django-rhetorica-2026-1.onrender.com
**Última actualización:** 2026-12-04

---

## 1. ¿Cuándo usar esta guía?

Usa esta guía cuando necesites **añadir un modelo de datos nuevo** al catálogo, por ejemplo:

| Ejemplo | Modelo nuevo | Por qué |
|---|---|---|
| Nuevo tipo de ejercicio (ej. "ordenar párrafos") | `EjercicioOrdenar` | El catálogo actual no lo soporta |
| Nueva técnica de lectura | `TecnicaLecturaV2` | Se quiere una clasificación adicional |
| Nuevo formato de evaluación | `EvaluacionOral` | Se quiere evaluar expresión oral |
| Nueva estructura de curso | `UnidadDidactica` | Se quiere agrupar lecciones por unidades |
| Nuevo recurso complementario | `AudioLectura` | Se quiere añadir audios a los textos |

**No uses esta guía para:**
- Añadir textos, ejercicios o técnicas **dentro de modelos existentes** (`Texto`, `EjercicioLectura`, `TecnicaLectura`). Para eso, usa el panel de administración (`/admin/`) o los scripts de seed.
- Modificar el contenido de un texto existente. Para eso, usa `/admin/core/texto/`.

---

## 2. Roles: quién hace qué

| Rol | Responsabilidad |
|---|---|
| **Profesor de Lengua Castellana** | Identifica la necesidad, define el modelo conceptual (qué campos necesita), redacta el contenido, verifica el resultado en la web. |
| **Administrador técnico** | Crea el modelo en Django, exporta los fixtures, commitea, configura Render, verifica logs. |

**Si eres profesor y no tienes acceso técnico**, pide al administrador que ejecute los pasos 4–8. Tú te encargas de los pasos 1–3 y 9.

---

## 3. Antes de empezar: checklist

- [ ] El modelo **no existe** ya en `core/models.py`.
- [ ] Tienes acceso al repositorio GitHub (`Hernank10/django-rhetorica-2026`).
- [ ] Tienes acceso a Render (Web service `django-rhetorica-2026-1`).
- [ ] Tienes el Python portable en `E:\PythonPortable_Django5\python.exe`.
- [ ] El proyecto local arranca (`python manage.py runserver 8000`).
- [ ] Has hecho `git pull origin main` para tener el último código.

---

## 4. Paso 1 — Definir el modelo (profesor + administrador)

### 4.1. ¿Qué información necesita el nuevo contenido?

Rellena esta ficha antes de tocar código:

Rellena esta ficha antes de tocar código:
Nombre del modelo: _______________________
Descripción: _______________________
Campos obligatorios: _______________________
Campos opcionales: _______________________
Relaciones con otros modelos: _______________________
Ejemplo de registro: _______________________

text

### 4.2. Ejemplo real: "EjercicioOrdenar"
Nombre del modelo: EjercicioOrdenar
Descripción: Ejercicio que pide ordenar párrafos de un texto
Campos obligatorios: texto (FK), tecnica (FK), enunciado, orden, fragmentos (JSON)
Campos opcionales: explicacion, dificultad
Relaciones: Texto (FK), TecnicaLectura (FK)
Ejemplo: {texto: 13, tecnica: 57, enunciado: "Ordena los párrafos",
fragmentos: ["P1", "P2", "P3", "P4"], correcta: [1,2,3,4]}

text

---

## 5. Paso 2 — Crear el modelo en Django (administrador)

### 5.1. Editar `core/models.py`

```powershell
notepad core\models.py
Añadir al final del archivo:

python
class EjercicioOrdenar(models.Model):
    texto = models.ForeignKey(Texto, on_delete=models.CASCADE, related_name="ejercicios_ordenar")
    tecnica = models.ForeignKey(TecnicaLectura, on_delete=models.CASCADE)
    enunciado = models.CharField(max_length=500)
    fragmentos = models.JSONField(default=list, help_text="Lista de párrafos a ordenar")
    correcta = models.JSONField(default=list, help_text="Lista de índices en orden correcto")
    explicacion = models.TextField(blank=True)
    orden = models.PositiveIntegerField(default=1)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["texto", "orden"]
        verbose_name = "Ejercicio de ordenar"
        verbose_name_plural = "Ejercicios de ordenar"

    def __str__(self):
        return f"{self.texto.titulo} - {self.enunciado[:50]}"
5.2. Crear la migración
powershell
E:\PythonPortable_Django5\python.exe manage.py makemigrations core
Salida esperada:

text
Migrations for 'core':
  core/migrations/00XX_ejercicioordenar.py
    - Create model EjercicioOrdenar
5.3. Aplicar la migración en local
powershell
E:\PythonPortable_Django5\python.exe manage.py migrate
Salida esperada:

text
Operations to perform:
  Apply all migrations: admin, auth, contenttypes, core, sessions
Running migrations:
  Applying core.00XX_ejercicioordenar... OK
5.4. Registrar en el admin (opcional pero recomendado)
powershell
notepad core\admin.py
Añadir:

python
from .models import EjercicioOrdenar

@admin.register(EjercicioOrdenar)
class EjercicioOrdenarAdmin(admin.ModelAdmin):
    list_display = ("id", "texto", "tecnica", "orden", "enunciado")
    list_filter = ("texto", "tecnica")
    search_fields = ("enunciado",)
5.5. Commitear el modelo y la migración
powershell
git add core/models.py core/admin.py core/migrations/00XX_ejercicioordenar.py
git commit -m "feat(core): añadir modelo EjercicioOrdenar + migración + admin"
git push origin main
6. Paso 3 — Crear contenido de prueba (profesor + administrador)
6.1. Opción A: desde el panel de administración (profesor)
Arranca el servidor local:

powershell
E:\PythonPortable_Django5\python.exe manage.py runserver 8000
Entra en http://127.0.0.1:8000/admin/.

Ve a Core → Ejercicios de ordenar → Añadir.

Rellena los campos con un ejemplo real.

Guarda.

6.2. Opción B: desde un script (administrador)
Crea scripts/seed_ejercicio_ordenar.py:

python
# scripts/seed_ejercicio_ordenar.py
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps

EJ_ORD = apps.get_model("core", "EjercicioOrdenar")
TX = apps.get_model("core", "Texto")
TEC = apps.get_model("core", "TecnicaLectura")

texto = TX.objects.get(id=13)  # El perro perdido
tec = TEC.objects.filter(nivel_mcer="A1", numero=57).first()  # Reconocer estructura

ej, created = EJ_ORD.objects.get_or_create(
    texto=texto,
    enunciado="Ordena los párrafos del cuento 'El perro perdido'",
    defaults={
        "tecnica": tec,
        "fragmentos": [
            "Lucía llevó a Toby al parque.",
            "Toby se alejó persiguiendo una paloma.",
            "Lucía lo buscó durante una hora.",
            "Un vecino le dijo que estaba en la fuente.",
        ],
        "correcta": [0, 1, 2, 3],
        "explicacion": "El cuento sigue el orden: inicio, nudo, búsqueda, desenlace.",
        "orden": 1,
    },
)
print(f"{'[OK] Creado' if created else '[SKIP] Ya existe'} EjercicioOrdenar id={ej.id}")
Ejecuta:

powershell
E:\PythonPortable_Django5\python.exe scripts\seed_ejercicio_ordenar.py
7. Paso 4 — Exportar el nuevo modelo con dumpdata (administrador)
7.1. Configurar UTF-8 en PowerShell
Crítico: sin esto, dumpdata falla con charmap codec can't encode character.

powershell
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"
⚠️ NUNCA uses > para redirigir la salida en PowerShell. Usa siempre --output.

7.2. Exportar el modelo nuevo
powershell
E:\PythonPortable_Django5\python.exe manage.py dumpdata core.EjercicioOrdenar --natural-foreign --natural-primary --indent 2 --output fixtures\ejercicio_ordenar.json
Qué hace cada flag:

Flag	Función
core.EjercicioOrdenar	Modelo a exportar
--natural-foreign	Exporta las FK como natural keys (ej. ["admin01"] en vez de 1)
--natural-primary	Exporta la PK como natural key (si el modelo tiene natural_key())
--indent 2	Formato legible (2 espacios)
--output fixtures/...	Archivo destino (evita redirección > que falla con UTF-8)
7.3. Verificar el tamaño y el contenido
powershell
(Get-Item fixtures\ejercicio_ordenar.json).Length / 1MB
Get-Content fixtures\ejercicio_ordenar.json -TotalCount 3
Salida esperada:

text
0.001    (o el tamaño en MB que corresponda)
[
{
  "model": "core.ejercicioordenar",
7.4. Verificar que no tiene BOM
powershell
$bytes = [System.IO.File]::ReadAllBytes("$PWD\fixtures\ejercicio_ordenar.json")
($bytes[0..2] | ForEach-Object { $_.ToString("X2") }) -join " "
Salida esperada: 5B 0D 0A (empieza por [, sin BOM). Si sale EF BB BF, el archivo tiene BOM. Para quitarlo:

powershell
$path = "fixtures\ejercicio_ordenar.json"
$content = [System.IO.File]::ReadAllText($path)
[System.IO.File]::WriteAllText($path, $content, [System.Text.UTF8Encoding]::new($false))
7.5. Validar el JSON
powershell
E:\PythonPortable_Django5\python.exe -c "import json; print('OK' if json.load(open('fixtures/ejercicio_ordenar.json', encoding='utf-8')) else 'ERROR')"
Salida esperada: OK

8. Paso 5 — Añadir el modelo a los scripts de despliegue (administrador)
8.1. Añadir a scripts/clear_content.py
Edita el script y añade "EjercicioOrdenar" a CONTENT_MODELS:

powershell
notepad scripts\clear_content.py
python
CONTENT_MODELS = [
    "Recurso", "ContenidoJSON", "Flashcard",
    "PreguntaEvaluacion", "EvaluacionCurso",
    "Leccion", "Modulo", "Curso",
    "EjercicioTecnica", "EjercicioGramatical", "EjercicioLinguistico",
    "EjercicioOrdenar",   # ← nuevo
    "Logro", "Certificacion",
]
⚠️ El orden importa: los modelos con FK a otros van después de sus dependencias.

8.2. Verificar que no tiene BOM
powershell
$bytes = [System.IO.File]::ReadAllBytes("$PWD\scripts\clear_content.py")
($bytes[0..2] | ForEach-Object { $_.ToString("X2") }) -join " "
Debe salir 23 0D 0A.

8.3. Commit y push
powershell
git add -f fixtures/ejercicio_ordenar.json scripts/clear_content.py
git commit -m "feat(core): añadir EjercicioOrdenar a fixtures y clear_content"
git push origin main
9. Paso 6 — Desplegar en Render (administrador)
9.1. Start Command temporal de carga
Render → Web service → Settings → Deploy → Start Command, poner:

text
python manage.py migrate --noinput && (python scripts/clear_content.py || true) && (python scripts/ensure_users.py || true) && python manage.py loaddata fixtures/content_catalog.json fixtures/bloque_cursos_lecciones.json fixtures/bloque_evaluaciones.json fixtures/content_linguistic.json fixtures/content_misc.json fixtures/ejercicio_ordenar.json && gunicorn django_retorica.wsgi:application --bind 0.0.0.0:$PORT
Nota: se añade fixtures/ejercicio_ordenar.json al final de la lista de loaddata.

Guarda → Render lanza redeploy automático (~5 min).

9.2. Verificar logs
Busca:

text
[OK] Borrados NNN EjercicioOrdenar
...
Installed NNNN object(s) from N fixture(s)
==> Your service is live 🎉
Cifras esperadas:

Installed incluye los 3904 anteriores + los nuevos de ejercicio_ordenar.json.

[OK] Borrados NNN EjercicioOrdenar (si había alguno de pruebas).

9.3. Revertir Start Command al mínimo
text
python manage.py migrate --noinput && gunicorn django_retorica.wsgi:application --bind 0.0.0.0:$PORT
Guarda → redeploy rápido (~1 min) → Live.

10. Paso 7 — Verificar en producción (profesor)
Entra en https://django-rhetorica-2026-1.onrender.com/ y comprueba:

□ El nuevo tipo de contenido aparece en el admin (/admin/core/ejercicioordenar/).
□ El nuevo tipo aparece en la web pública (si tiene vista asociada).
□ El contenido de prueba se muestra correctamente.
□ Al interactuar (si aplica), responde sin errores.
□ Los textos, cursos y flashcards antiguos siguen funcionando.
Si algo falla, el administrador debe revisar los logs de Render.

11. Errores comunes y soluciones
Error	Causa	Solución
charmap codec can't encode	PowerShell usa charmap al redirigir con >	Usar --output + $env:PYTHONUTF8="1"
fixture not found	El JSON no está en GitHub	git add + commit + push + verificar en GitHub
User matching query does not exist: field_value was '['admin01']'	El fixture referencia admin01 como natural key y no existe en Render	scripts/ensure_users.py antes de loaddata
UniqueViolation: duplicate key	BD con datos residuales de intentos anteriores	scripts/clear_content.py antes de loaddata
SyntaxError en el script	BOM al inicio del .py	Quitar BOM con UTF8Encoding($false)
No such table: core_ejercicioordenar	La migración no se aplicó en Render	El migrate del Start Command la aplica. Verificar que el commit de la migración está en GitHub
ModuleNotFoundError: core.models	El modelo no está bien importado	Revisar core/models.py
Deploy falla en 0.9s	build.sh con migrate o CRLF	build.sh mínimo + LF
Deploy falla en 43s	migrate sin BD o loaddata con natural keys inexistentes	ensure_users.py antes de loaddata
El nuevo contenido no se ve en la web	Falta vista/template/url	Crear vista + template + url en core/views.py, core/templates/, core/urls.py
12. Checklist final (profesor + administrador)
Profesor
□ He definido el modelo conceptual (ficha del paso 4.1).
□ He creado contenido de prueba en /admin/.
□ He verificado que el contenido se muestra correctamente en local.
□ He verificado que el contenido se muestra correctamente en producción.
□ He comprobado que los textos/cursos/flashcards antiguos siguen funcionando.
Administrador
□ He creado el modelo en core/models.py.
□ He creado la migración (makemigrations + migrate).
□ He registrado el modelo en core/admin.py (opcional).
□ He exportado el fixture con dumpdata --natural-foreign --natural-primary --indent 2 --output.
□ He verificado que el fixture no tiene BOM.
□ He validado que el fixture es JSON válido.
□ He añadido el modelo a scripts/clear_content.py.
□ He commiteado y pusheado el modelo, la migración, el fixture y el script.
□ He configurado el Start Command temporal con loaddata del nuevo fixture.
□ He verificado los logs (Installed NNNN, live 🎉).
□ He revertido el Start Command al mínimo (migrate && gunicorn).
13. Ejemplo completo: añadir "EjercicioOrdenar"
Paso	Acción	Comando
1	Añadir modelo	notepad core/models.py
2	Crear migración	python manage.py makemigrations core
3	Aplicar migración	python manage.py migrate
4	Registrar en admin	notepad core/admin.py
5	Commit modelo	git add core/models.py core/admin.py core/migrations/00XX_*.py
6	Push modelo	git commit -m "feat(core): EjercicioOrdenar" && git push origin main
7	Crear contenido	python scripts/seed_ejercicio_ordenar.py
8	Configurar UTF-8	$env:PYTHONUTF8="1"; $env:PYTHONIOENCODING="utf-8"
9	Exportar fixture	python manage.py dumpdata core.EjercicioOrdenar --natural-foreign --natural-primary --indent 2 --output fixtures/ejercicio_ordenar.json
10	Verificar JSON	python -c "import json; print(json.load(open('fixtures/ejercicio_ordenar.json')))"
11	Añadir a clear_content	notepad scripts/clear_content.py
12	Commit fixture + script	git add -f fixtures/ejercicio_ordenar.json scripts/clear_content.py
13	Push	git commit -m "feat: fixture EjercicioOrdenar" && git push origin main
14	Start Command temporal	Render → Settings → Start Command (con loaddata ... ejercicio_ordenar.json)
15	Verificar logs	Render → Logs → Installed NNNN + live 🎉
16	Revertir Start Command	python manage.py migrate --noinput && gunicorn ...
17	Verificar en web	/admin/core/ejercicioordenar/ + web pública
14. Referencias
Modelo Django: https://docs.djangoproject.com/en/5.2/topics/db/models/

Migraciones: https://docs.djangoproject.com/en/5.2/topics/migrations/

dumpdata: https://docs.djangoproject.com/en/5.2/ref/django-admin/#dumpdata

loaddata: https://docs.djangoproject.com/en/5.2/ref/django-admin/#loaddata

Admin de Django: https://docs.djangoproject.com/en/5.2/ref/contrib/admin/

Documentación del proyecto: docs/DEPLOY_RENDER_EXITOSO.md, docs/GUIA_RENDER_DEPLOY.md

Scripts: scripts/clear_content.py, scripts/ensure_users.py

Fin de la guía. Última actualización: 2026-12-04.

text

---

## Cómo commitear la guía

```powershell
git add docs/GUIA_NUEVO_CONTENIDO.md
git commit -m "docs: guia para anadir nuevo tipo de contenido (dumpdata, fixtures, deploy)"
git push origin main
Salida esperada:

text
[main xxxxxxx] docs: guia para anadir nuevo tipo de contenido
 1 file changed, NNN insertions(+)
 create mode 100644 docs/GUIA_NUEVO_CONTENIDO.md
Qué cubre la guía
Sección	Contenido
1	Cuándo usar la guía (ejemplos: nuevo tipo de ejercicio, técnica, evaluación, unidad)
2	Roles: profesor vs administrador
3	Checklist antes de empezar
4	Definir el modelo (ficha + ejemplo real)
5	Crear modelo en Django (models.py, makemigrations, migrate, admin.py)
6	Crear contenido de prueba (admin o script seed_*)
7	Exportar con dumpdata (UTF-8, --natural-foreign, --natural-primary, --indent 2, --output) + verificar BOM + validar JSON
8	Añadir el modelo a clear_content.py
9	Desplegar en Render (Start Command temporal + verificar logs + revertir)
10	Verificar en producción (profesor)
11	Errores comunes y soluciones (charmap, admin01, UniqueViolation, BOM, 0.9s, 43s)
12	Checklist final (profesor + administrador)
13	Ejemplo completo paso a paso con comandos
14	Referencias
Lo más importante de la guía
--natural-foreign + --natural-primary son obligatorios para que las FKs viajen como usernames (no IDs), y funcionen en Render.

--output en vez de >: PowerShell usa charmap y falla con emojis.

$env:PYTHONUTF8="1" antes de dumpdata.

Quitar BOM de los .py y .json antes de commitear.

Añadir el modelo a clear_content.py antes de recargar.

Start Command temporal con loaddata del nuevo fixture, luego revertir al mínimo.

Verificar en los 3 sitios: admin, web pública, y que lo antiguo sigue funcionando.

Con esta guía, cualquier profesor o administrador puede añadir un nuevo tipo de contenido de forma segura, sin romper el catálogo existente ni el despliegue en Render.
