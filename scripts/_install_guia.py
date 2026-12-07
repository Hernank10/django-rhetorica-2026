"""
INSTALADOR AUTOMATICO: integra la guia de certificados en /lectura/

Hace 4 cosas (idempotente: si ya esta, no duplica):
  1. Anade guia_certificados() a core/views_lectura.py
  2. Anade ruta a core/urls_lectura.py
  3. Crea core/templates/core/lectura/guia_certificados.html
  4. Anade tarjeta a core/templates/core/lectura/indice.html

NO crea docs/GUIA_CERTIFICADOS.md: eso lo haces tu en Notepad.
"""
import sys
from pathlib import Path

OK, WARN, FAIL = [], [], []
def ok(m):   OK.append(m);   print(f"  [OK]   {m}")
def warn(m): WARN.append(m); print(f"  [WARN] {m}")
def fail(m): FAIL.append(m); print(f"  [FAIL] {m}")

def header(n, title):
    print(); print("=" * 78); print(f"[{n}] {title}"); print("=" * 78)

# ══════════════════════════════════════════════════════════════════
# [0] Precondiciones
# ══════════════════════════════════════════════════════════════════
header(0, "Precondiciones")

guia = Path("docs/GUIA_CERTIFICADOS.md")
if not guia.exists():
    fail("docs/GUIA_CERTIFICADOS.md NO existe")
    print("       Creala primero en Notepad (UTF-8 sin BOM)")
    sys.exit(1)
ok(f"Guia existe ({guia.stat().st_size} bytes)")

try:
    import markdown
    ok(f"markdown instalado (v{markdown.__version__})")
except ImportError:
    fail("markdown NO instalado")
    print("       pip install markdown")
    sys.exit(1)

views = Path("core/views_lectura.py")
urls = Path("core/urls_lectura.py")
tpl_guia = Path("core/templates/core/lectura/guia_certificados.html")
tpl_indice = Path("core/templates/core/lectura/indice.html")

for f in [views, urls, tpl_indice]:
    if not f.exists():
        fail(f"Archivo NO existe: {f}")
        sys.exit(1)
    ok(f"Existe: {f}")

# ══════════════════════════════════════════════════════════════════
# [1] Anadir vista a core/views_lectura.py
# ══════════════════════════════════════════════════════════════════
header(1, "Vista en core/views_lectura.py")

content = views.read_text(encoding="utf-8")

if "def guia_certificados" in content:
    ok("La funcion guia_certificados() ya existe (no se duplica)")
else:
    vista = '''


# ══════════════════════════════════════════════════════════════════
# Vista de la guia de certificados
# ══════════════════════════════════════════════════════════════════
from pathlib import Path as _Path
from django.conf import settings as _settings
from django.shortcuts import render as _render


def guia_certificados(request):
    """Renderiza docs/GUIA_CERTIFICADOS.md como HTML."""
    guia_path = _Path(_settings.BASE_DIR) / "docs" / "GUIA_CERTIFICADOS.md"

    if not guia_path.exists():
        return _render(request, "core/lectura/guia_certificados.html", {
            "titulo": "Guia no disponible",
            "contenido_html": (
                "<p class='text-danger'>La guia aun no esta disponible. "
                "Contacta con el administrador.</p>"
            ),
        })

    try:
        import markdown
        md_content = guia_path.read_text(encoding="utf-8")
        contenido_html = markdown.markdown(
            md_content,
            extensions=["extra", "toc", "tables", "fenced_code", "sane_lists"],
        )
    except ImportError:
        contenido_html = "<pre>" + guia_path.read_text(encoding="utf-8") + "</pre>"

    return _render(request, "core/lectura/guia_certificados.html", {
        "titulo": "Guia para obtener certificados",
        "contenido_html": contenido_html,
    })
'''
    content = content.rstrip() + vista + "\n"
    views.write_text(content, encoding="utf-8")
    ok("Anadida funcion guia_certificados() al final de views_lectura.py")

# ══════════════════════════════════════════════════════════════════
# [2] Anadir URL a core/urls_lectura.py
# ══════════════════════════════════════════════════════════════════
header(2, "Ruta en core/urls_lectura.py")

content = urls.read_text(encoding="utf-8")

if "guia_certificados" in content:
    ok("La ruta guia_certificados ya existe (no se duplica)")
else:
    # Buscar la lista urlpatterns y anadir al final del cierre
    import re

    # Verificar que tiene urlpatterns
    if "urlpatterns" not in content:
        fail("No se encontro 'urlpatterns' en urls_lectura.py")
        sys.exit(1)

    # Estrategia: insertar antes del ultimo "]" de urlpatterns
    # Buscar la posicion del ultimo ]
    pos = content.rfind("]")
    if pos == -1:
        fail("No se encontro el cierre ']' de urlpatterns")
        sys.exit(1)

    nueva_linea = '    path("guia-certificados/", views_lectura.guia_certificados, name="guia_certificados"),\n'
    # Insertar antes del ]
    nuevo = content[:pos] + nueva_linea + content[pos:]

    # Verificar que importa views_lectura
    if "views_lectura" not in content and "from core import" not in content:
        # Anadir import al principio
        lines = nuevo.split("\n")
        for i, line in enumerate(lines):
            if line.startswith("from ") or line.startswith("import "):
                continue
            lines.insert(i, "from core import views_lectura")
            break
        nuevo = "\n".join(lines)
        ok("Anadido import: from core import views_lectura")

    urls.write_text(nuevo, encoding="utf-8")
    ok("Anadida ruta guia-certificados/ a urls_lectura.py")

# ══════════════════════════════════════════════════════════════════
# [3] Crear template guia_certificados.html
# ══════════════════════════════════════════════════════════════════
header(3, "Template guia_certificados.html")

if tpl_guia.exists():
    ok(f"Template ya existe ({tpl_guia.stat().st_size} bytes)")
else:
    template = '''{% extends 'core/estudiante/base.html' %}
{% block panel %}
<div class="container-fluid">

    <nav aria-label="breadcrumb">
        <ol class="breadcrumb">
            <li class="breadcrumb-item"><a href="{% url 'indice' %}">Lectura</a></li>
            <li class="breadcrumb-item active">Guia de certificados</li>
        </ol>
    </nav>

    <div class="d-flex justify-content-between align-items-center mb-4">
        <h2 class="mb-0"><i class="fas fa-certificate"></i> {{ titulo }}</h2>
        <a href="{% url 'indice' %}" class="btn btn-outline-secondary">
            <i class="fas fa-arrow-left"></i> Volver a lectura
        </a>
    </div>

    <div class="guia-contenido">
        {{ contenido_html|safe }}
    </div>

    <hr class="my-5">
    <div class="text-center">
        <p class="text-muted">Todo listo para obtener tu certificado?</p>
        <a href="{% url 'indice' %}" class="btn btn-primary btn-lg">
            Ir a los textos de lectura
        </a>
    </div>

</div>

<style>
.guia-contenido { max-width: 900px; margin: 0 auto; line-height: 1.7; }
.guia-contenido h1 { margin-top: 1.5rem; margin-bottom: 1rem; font-weight: 700; }
.guia-contenido h2 { margin-top: 2.5rem; margin-bottom: 1rem; border-bottom: 2px solid #dee2e6; padding-bottom: .5rem; font-weight: 600; }
.guia-contenido h3 { margin-top: 1.5rem; margin-bottom: .75rem; font-weight: 600; }
.guia-contenido h4 { margin-top: 1.25rem; margin-bottom: .5rem; font-weight: 600; }
.guia-contenido table { width: 100%; margin: 1rem 0; border-collapse: collapse; font-size: .95rem; }
.guia-contenido table th, .guia-contenido table td { border: 1px solid #dee2e6; padding: .5rem .75rem; }
.guia-contenido table th { background: #f8f9fa; text-align: left; }
.guia-contenido table tr:nth-child(even) { background: #fdfdfd; }
.guia-contenido code { background: #f8f9fa; padding: .15rem .4rem; border-radius: .25rem; font-size: .9em; color: #d63384; }
.guia-contenido pre { background: #f8f9fa; padding: 1rem; border-radius: .5rem; overflow-x: auto; border-left: 4px solid #0d6efd; }
.guia-contenido pre code { background: transparent; padding: 0; color: inherit; }
.guia-contenido blockquote { border-left: 4px solid #0d6efd; padding: .5rem 1rem; margin: 1rem 0; color: #495057; background: #f0f7ff; border-radius: 0 .25rem .25rem 0; }
.guia-contenido ul, .guia-contenido ol { margin: .75rem 0; padding-left: 1.5rem; }
.guia-contenido li { margin: .25rem 0; }
.guia-contenido hr { margin: 2rem 0; border-top: 1px solid #dee2e6; }
.guia-contenido a { color: #0d6efd; text-decoration: none; }
.guia-contenido a:hover { text-decoration: underline; }
</style>
{% endblock %}
'''
    tpl_guia.parent.mkdir(parents=True, exist_ok=True)
    tpl_guia.write_text(template, encoding="utf-8")
    ok(f"Template creado ({tpl_guia.stat().st_size} bytes)")

# ══════════════════════════════════════════════════════════════════
# [4] Anadir tarjeta al indice
# ══════════════════════════════════════════════════════════════════
header(4, "Tarjeta en el indice")

content = tpl_indice.read_text(encoding="utf-8")

if "guia_certificados" in content:
    ok("La tarjeta ya existe en el indice (no se duplica)")
else:
    tarjeta = '''
    <div class="card border-primary mb-4 shadow-sm">
        <div class="card-body d-flex justify-content-between align-items-center">
            <div>
                <h5 class="card-title mb-1"><i class="fas fa-certificate"></i> Guia de certificados</h5>
                <p class="card-text text-muted mb-0">
                    Como obtener, verificar y descargar tus certificados. Para estudiantes, docentes, administradores y programadores.
                </p>
            </div>
            <a href="{% url 'guia_certificados' %}" class="btn btn-primary ms-3">
                Leer la guia <i class="fas fa-arrow-right"></i>
            </a>
        </div>
    </div>
'''

    # Buscar {% block panel %} y anadir justo despues
    marker = "{% block panel %}"
    if marker in content:
        pos = content.find(marker) + len(marker)
        content = content[:pos] + "\n" + tarjeta + content[pos:]
        tpl_indice.write_text(content, encoding="utf-8")
        ok("Tarjeta anadida al principio de {% block panel %}")
    else:
        fail("No se encontro {% block panel %} en el indice")
        sys.exit(1)

# ══════════════════════════════════════════════════════════════════
# [5] Verificar compilacion
# ══════════════════════════════════════════════════════════════════
header(5, "Verificacion de compilacion")

import subprocess
r = subprocess.run(
    [sys.executable, "-m", "py_compile", str(views), str(urls)],
    capture_output=True, text=True
)
if r.returncode == 0:
    ok("views_lectura.py y urls_lectura.py compilan")
else:
    fail(f"Error de compilacion: {r.stderr}")
    sys.exit(1)

# ══════════════════════════════════════════════════════════════════
# [6] RESUMEN
# ══════════════════════════════════════════════════════════════════
header(6, "RESUMEN")

print()
print(f"  OK:   {len(OK)}")
print(f"  WARN: {len(WARN)}")
print(f"  FAIL: {len(FAIL)}")

if FAIL:
    print()
    for f in FAIL: print(f"    [FAIL] {f}")
    sys.exit(1)

print()
print("=" * 78)
print("*** INSTALACION COMPLETA ***")
print("=" * 78)
print()
print("  SIGUIENTE PASO:")
print("    E:\\PythonPortable_Django5\\python.exe manage.py runserver")
print()
print("  LUEGO ABRE EN EL NAVEGADOR:")
print("    http://127.0.0.1:8000/lectura/")
print("    -> Debe aparecer la tarjeta 'Guia de certificados'")
print("    -> Click en 'Leer la guia' -> /lectura/guia-certificados/")