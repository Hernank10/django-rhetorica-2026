# Despliegue en Render — django-rhetorica-2026

**Estado: LIVE y funcional**
**URL:** https://django-rhetorica-2026-1.onrender.com
**Última actualización:** 2026-12-04
**BD:** PostgreSQL 18 free (expira 2026-12-31)

---

## 1. Resumen del stack

| Componente | Servicio | Plan | Región |
|---|---|---|---|
| Web service | Render Python 3 | Free | Oregon (US West) |
| Base de datos | Render PostgreSQL 18 | Free (expira 31/12/2026) | Oregon |
| Repositorio | GitHub `Hernank10/django-rhetorica-2026` | — | Rama `main` |
| Python local | Portable `E:\PythonPortable_Django5\python.exe` (3.12.4) | — | — |

**URL de producción:** https://django-rhetorica-2026-1.onrender.com

---

## 2. Configuración final de Render (estado estable)

### 2.1. Build Command
bash build.sh

text

**Contenido de `build.sh` (raíz del repo):**

```bash
#!/usr/bin/env bash
set -o errexit
echo "=== BUILD START ==="
pip install -r requirements.txt
python manage.py collectstatic --noinput
echo "=== BUILD DONE ==="
Reglas:

❌ NUNCA poner migrate en build (no hay BD en build).

❌ NUNCA poner seeds ni scripts que toquen la BD en build.

✅ Guardar con finales de línea LF (no CRLF). Añadir .gitattributes:

text
*.sh text eol=lf
2.2. Start Command (estable, producción)
text
python manage.py migrate --noinput && gunicorn django_retorica.wsgi:application --bind 0.0.0.0:$PORT
migrate va siempre en Start Command, nunca en Build.

No incluye loaddata ni clear_content.py (ya se ejecutaron una vez).

Evita que Render recargue fixtures en cada reinicio (spin-down/wake-up cada 15 min).

2.3. Variables de entorno
Variable	Valor
DATABASE_URL	Internal Database URL de django-rhetorica-db
DJANGO_SETTINGS_MODULE	django_retorica.settings.dev
2.4. Obtener DATABASE_URL
Render → Databases → django-rhetorica-db.

En Connections, copiar Internal Database URL.

Pegar en Environment → DATABASE_URL.

⚠️ Usar la Internal, no la External. Solo resuelve dentro de la misma región (Oregon).

3. Fixtures del catálogo (en GitHub)
Fixture	Contenido	Objetos	Tamaño
fixtures/content_catalog.json	Texto + EjercicioLectura + Técnicas	~1900	2.2 MB
fixtures/bloque_cursos_lecciones.json	Curso + Modulo + Leccion + Recurso	1008	—
fixtures/bloque_evaluaciones.json	EvaluacionCurso + PreguntaEvaluacion	348	—
fixtures/content_linguistic.json	EjercicioLinguistico + TecnicaLinguistica + EjercicioGramatical + EjercicioTecnica	2548	2.1 MB
fixtures/content_misc.json	Recurso + ContenidoJSON + Flashcard + Logro + Certificacion	807	1.1 MB
Total cargado en Render: ~3904 objetos.

⚠️ No cargar modelos user-dependent (Respuesta, LogroObtenido, CertificacionObtenida, Notificacion, Progreso*, Review). Se regeneran al usar la app. Sus fixtures pueden fallar con NotNullViolation: user_id si algún registro tiene user=null.

4. Scripts auxiliares de despliegue (en GitHub)
Script	Función
scripts/clear_content.py	Borra solo modelos de contenido (Curso, Leccion, Ejercicio*, Recurso, Flashcard, Logro, Certificacion). Preserva usuarios. Quitar BOM antes de commitear.
scripts/ensure_users.py	Garantiza que existan los usuarios que los fixtures necesitan como natural key (admin01, testprofe01, etc.). Idempotente (get_or_create). Quitar BOM antes de commitear.
Contenido de ensure_users.py:

python
# scripts/ensure_users.py
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.contrib.auth import get_user_model

U = get_user_model()
USERS = [
    "admin01", "admin02", "admin03",
    "admin_pilot_01", "admin_pilot_02", "admin_pilot_03",
    "testadmin1", "testadmin2", "testadmin3",
    "testprofe01", "testprofe02", "testprofe03",
    "testest001", "testest002", "testest003",
]
creados = 0
for username in USERS:
    obj, created = U.objects.get_or_create(
        username=username,
        defaults={
            "email": f"{username}@rhetorica.local",
            "is_staff": username.startswith(("admin", "testadmin", "testprofe")),
            "is_superuser": username.startswith(("admin", "testadmin")),
        },
    )
    if created:
        obj.set_password("Test1234!")
        obj.save()
        creados += 1
        print(f"[OK] Creado {username}")
    else:
        print(f"[SKIP] {username} ya existe")

print(f"[OK] Total creados: {creados} / {len(USERS)}")
5. Comandos usados para el despliegue exitoso
5.1. Exportar fixtures en local (UTF-8)
powershell
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"

# Catálogo base (Textos + EjerciciosLectura + Técnicas)
E:\PythonPortable_Django5\python.exe manage.py dumpdata core.Texto core.EjercicioLectura core.TecnicaLectura core.TecnicaSintactica core.TecnicaGramatical --natural-foreign --natural-primary --indent 2 --output fixtures\content_catalog.json

# Cursos + Lecciones
E:\PythonPortable_Django5\python.exe manage.py dumpdata core.Curso core.Modulo core.Leccion core.Recurso --natural-foreign --indent 2 --output fixtures\bloque_cursos_lecciones.json

# Evaluaciones
E:\PythonPortable_Django5\python.exe manage.py dumpdata core.EvaluacionCurso core.PreguntaEvaluacion --natural-foreign --indent 2 --output fixtures\bloque_evaluaciones.json

# Lingüísticos + Gramática
E:\PythonPortable_Django5\python.exe manage.py dumpdata core.EjercicioLinguistico core.TecnicaLinguistica core.EjercicioGramatical core.EjercicioTecnica --natural-foreign --natural-primary --indent 2 --output fixtures\content_linguistic.json

# Miscelánea
E:\PythonPortable_Django5\python.exe manage.py dumpdata core.Recurso core.ContenidoJSON core.Flashcard core.Logro core.Certificacion --natural-foreign --natural-primary --indent 2 --output fixtures\content_misc.json
⚠️ NUNCA usar > para redirigir en PowerShell: usa charmap y falla con emojis. Usar siempre --output.

5.2. Quitar BOM de scripts .py (en PowerShell)
powershell
$path = "scripts\clear_content.py"
$content = [System.IO.File]::ReadAllText($path)
[System.IO.File]::WriteAllText($path, $content, [System.Text.UTF8Encoding]::new($false))
$bytes = [System.IO.File]::ReadAllBytes($path)
($bytes[0..2] | ForEach-Object { $_.ToString("X2") }) -join " "
Debe salir 23 0D 0A (empieza por #). Si sale EF BB BF, todavía tiene BOM.

5.3. Commit y push
powershell
git add -f scripts/clear_content.py scripts/ensure_users.py
git add fixtures/*.json
git commit -m "fix(deploy): scripts y fixtures para carga completa en Render"
git push origin main
git log origin/main --oneline -3
5.4. Start Command temporal para carga (una sola vez)
En Render → Settings → Deploy → Start Command:

text
python manage.py migrate --noinput && (python scripts/clear_content.py || true) && (python scripts/ensure_users.py || true) && python manage.py loaddata fixtures/bloque_cursos_lecciones.json fixtures/bloque_evaluaciones.json fixtures/content_linguistic.json && gunicorn django_retorica.wsgi:application --bind 0.0.0.0:$PORT
Qué hace cada parte:

Parte	Función
migrate	Asegura tablas
(clear_content.py || true)	Borra contenido residual. || true evita que el deploy caiga si falla
(ensure_users.py || true)	Crea admin01 y compañía si faltan. || true evita caída
loaddata 3 fixtures	Carga cursos + evaluaciones + lingüísticos. admin01 ya existe → natural keys resuelven
gunicorn	Arranca
Los paréntesis son críticos: agrupan comando || true para que la cadena && continúe aunque el comando opcional falle. Sin paréntesis, a && b && c || true && d solo protege c, no b.

Resultado esperado en logs:

text
[OK] Borrados 100 EjercicioTecnica
[OK] Borrados 810 EjercicioGramatical
...
[OK] Creado admin01
...
Installed 3904 object(s) from 3 fixture(s)
==> Your service is live 🎉
5.5. Start Command definitivo (después de cargar)
text
python manage.py migrate --noinput && gunicorn django_retorica.wsgi:application --bind 0.0.0.0:$PORT
Guarda → redeploy rápido (~1 min) → Live.

6. Errores encontrados y soluciones
Error	Causa	Solución
charmap codec can't encode character '\U0001f331'	PowerShell usa charmap al redirigir con >	Usar --output en dumpdata + $env:PYTHONUTF8="1" + $env:PYTHONIOENCODING="utf-8"
User matching query does not exist: field_value was '['admin01']'	El fixture referencia admin01 como natural key, pero no existe en Render	scripts/ensure_users.py antes de loaddata
UniqueViolation: duplicate key ... (tecnica_id, orden)=(31,1)	BD de Render con datos residuales de intentos anteriores	scripts/clear_content.py antes de loaddata
can't open file 'scripts/clear_content.py'	El script no está commiteado o no está en el deploy actual	git add -f + commit + push + verificar git log origin/main
SyntaxError en clear_content.py	BOM UTF-8 al inicio del archivo	Quitar BOM con UTF8Encoding($false)
Deploy falla en 0,9 s	build.sh con migrate o CRLF	build.sh mínimo (solo pip install + collectstatic) + LF
Deploy falla en 43 s	migrate sin BD o loaddata con natural keys inexistentes	Verificar DATABASE_URL + ensure_users.py antes de loaddata
Deploy falla en 19 min	loaddata falló y gunicorn no arrancó (timeout)	Revisar traceback al final del log
could not translate host name "dpg-xxx-a"	BD expirada o en otra región	Crear nueva PostgreSQL en Oregon + actualizar DATABASE_URL
Start Command sin paréntesis: a && b && c || true && d	|| true solo protege c, no b	Usar paréntesis: a && (b || true) && (c || true) && d
7. Verificación final del despliegue
7.1. URLs a comprobar
Página	Debe mostrar
/	Home carga (200)
/lectura/	64 textos, A1 10/10, A2 10, B1 8, B2 7, C1 7, C2 4
/lectura/13/	39 ejercicios, cuerpo 4 párrafos
/lectura/47/	29 ejercicios
/lectura/52/	20 ejercicios
/lectura/flashcards/	192 flashcards
/cursos/	27 cursos
/cursos/curso-13/	Módulos del curso
/practicar/30120/	Ejercicio lingüístico funcional
/biblioteca/	564 recursos
/dashboard/gamificacion/	26 logros
/certificaciones/	6 certificaciones
/estudiante/ranking/	Ranking funcional
/estudiante/estadisticas/	Estadísticas funcionales
7.2. Login de prueba
Usuario	Password	Rol
admin01	Test1234!	Superusuario
testadmin1	Test1234!	Admin
testprofe01	Test1234!	Profesor
testest001	Test1234!	Estudiante
7.3. Comandos de verificación en local (opcional)
powershell
E:\PythonPortable_Django5\python.exe scripts\_auditoria_full.py --nivel A1
E:\PythonPortable_Django5\python.exe scripts\pilot_test.py
8. Mantenimiento: qué hacer en cada situación
8.1. Actualizar el catálogo (nuevos textos, ejercicios, etc.)
powershell
# 1. Exportar en local
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"
E:\PythonPortable_Django5\python.exe manage.py dumpdata core.Texto core.EjercicioLectura core.TecnicaLectura core.TecnicaSintactica core.TecnicaGramatical --natural-foreign --natural-primary --indent 2 --output fixtures\content_catalog.json

# 2. Commit y push
git add fixtures/content_catalog.json
git commit -m "fixtures: actualizar catálogo"
git push origin main

# 3. En Render: Start Command temporal
# python manage.py migrate && (python scripts/clear_content.py || true) && python manage.py loaddata fixtures/content_catalog.json && gunicorn ...
# 4. Revertir Start Command al mínimo
8.2. Añadir un nuevo tipo de contenido
Exportar el modelo nuevo con dumpdata core.NuevoModelo --natural-foreign --natural-primary --indent 2 --output fixtures/nuevo.json.

Añadirlo al Start Command temporal (junto a los demás loaddata).

Añadirlo a CONTENT_MODELS de clear_content.py.

Commit y push.

8.3. Cuando la BD free expire (31/12/2026)
Opción A (recomendado): migrar al plan de $6/mes

Render → Databases → django-rhetorica-db → Plan → Basic ($6/mes).

In-place, sin pérdida de datos.

Opción B: recrear la BD cada 30 días (gratis)

Render → New → PostgreSQL (Oregon, Free, PG 18).

Copiar Internal Database URL.

Actualizar DATABASE_URL en el web service.

Start Command temporal con clear_content + ensure_users + loaddata.

Revertir Start Command.

8.4. Rollback a un deploy anterior
Render → Deploys → seleccionar commit → Rollback. Solo cambia el código, no la BD.

9. Estado final del proyecto (2026-12-04)
Componente	Estado
Web service	✅ Live
BD PostgreSQL	✅ Available (expira 31/12/2026)
Catálogo	✅ 64 textos, 1207 ejercicios, 600 técnicas lectura, 810 gramática, 100 sintaxis
Cursos	✅ 27 cursos, 93 módulos, 324 lecciones
Evaluaciones	✅ 63 EvaluacionCurso, 285 PreguntaEvaluacion
Lingüísticos	✅ 1628 EjercicioLinguistico
Recursos	✅ 564 recursos, 19 ContenidoJSON
Flashcards	✅ 192
Logros	✅ 26
Certificaciones	✅ 6
Usuarios	✅ 219+ (9 superusuarios, 18 profesores, 192 estudiantes)
Pilot test	✅ 13/13 OK
Commits clave	3d2d351 (52), 937934e (13), 59f8a09 (47), 953ccc1 (docs A1), 1312762 (fixtures UTF-8), ee1e2e9 (ensure_users)
10. Aviso crítico: BD free expira el 31/12/2026
"Your database will expire on December 31, 2026. The database will be deleted unless you upgrade to a paid compute plan."

Opciones:

Migrar a $6/mes antes del 31/12 (recomendado si va en serio).

Recrear la BD cada 30 días (procedimiento en §8.3).

11. Referencias
Render: https://render.com/docs/deploy-django

Render Free limitations: https://render.com/docs/free

Django dumpdata: https://docs.djangoproject.com/en/5.2/ref/django-admin/#dumpdata

Django loaddata: https://docs.djangoproject.com/en/5.2/ref/django-admin/#loaddata

Docs internas: docs/SPRINT_A1_CIERRE.md, docs/GUIA_RENDER_DEPLOY.md

Scripts: scripts/clear_content.py, scripts/ensure_users.py, scripts/_auditoria_full.py, scripts/pilot_test.py

Fin del documento. Última actualización: 2026-12-04.
Estado: LIVE — https://django-rhetorica-2026-1.onrender.com

text

---

## Cómo commitear la documentación

```powershell
git add docs/DEPLOY_RENDER_EXITOSO.md
git commit -m "docs: documentar despliegue completo en Render (stack, fixtures, scripts, errores, mantenimiento)"
git push origin main
Salida esperada:

text
[main xxxxxxx] docs: documentar despliegue completo en Render
 1 file changed, NNN insertions(+)
 create mode 100644 docs/DEPLOY_RENDER_EXITOSO.md
Qué cubre el documento
Sección	Contenido
1	Stack (web, BD, GitHub, Python)
2	Configuración final de Render (Build Command, Start Command, env vars, DATABASE_URL)
3	Fixtures del catálogo (5 archivos, ~3904 objetos)
4	Scripts auxiliares (clear_content.py, ensure_users.py) con su código
5	Comandos usados para el despliegue exitoso (exportar, quitar BOM, commit, Start Command temporal, definitivo)
6	Errores encontrados y soluciones (charmap, admin01, UniqueViolation, BOM, 0.9s, 43s, 19min, hostname, paréntesis)
7	Verificación final (URLs, logins, comandos)
8	Mantenimiento (actualizar catálogo, añadir contenido, BD expira, rollback)
9	Estado final del proyecto
10	Aviso de expiración de la BD
11	Referencias
Lo más importante del documento
Start Command definitivo: python manage.py migrate --noinput && gunicorn django_retorica.wsgi:application --bind 0.0.0.0:$PORT

El Start Command temporal con clear_content + ensure_users + loaddata solo se usa una vez para cargar datos. Después se revierte.

Los paréntesis ( ... || true ) son críticos para que clear_content.py y ensure_users.py no rompan la cadena si fallan.

Nunca usar > para dumpdata en PowerShell: usar --output + $env:PYTHONUTF8="1".

No cargar modelos user-dependent (Respuesta, Logro, etc.) como fixtures.

La BD free expira el 31/12/2026: migrar a $6/mes o recrear cada 30 días.

Con este documento, cualquier persona puede reproducir el despliegue completo desde cero o recuperarlo cuando la BD expire.