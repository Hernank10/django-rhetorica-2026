"""
Tarjeta contextual para /corpus/ (Explorador de corpus).
Explica KWIC y frecuencias, muestra composicion y conecta con POS.

Ajustado al diagnostico real:
  - Bloque 'content' (no 'panel')
  - extends 'estudiante/base.html' (sin core/)
  - URLs: corpus_concordancia, corpus_frecuencias, pos_corpus
  - corpus_estadisticas y corpus_ngramas NO existen (404)

Idempotente: si ya existe 'tarjeta-corpus-info', no hace nada.
"""
import os
import re
import sys
import subprocess
from pathlib import Path

TPL = Path("core/templates/core/corpus/indice.html")
ID_NUEVA = "tarjeta-corpus-info"
ID_VIEJA = "tarjeta-guia-certificados"

print("=" * 78)
print("TARJETA CONTEXTUAL EN /corpus/")
print("=" * 78)

if not TPL.exists():
    print(f"[FAIL] No existe {TPL}")
    sys.exit(1)

content = TPL.read_text(encoding="utf-8")
print(f"\n[1] Template: {TPL}")
print(f"    Tamano: {len(content)} bytes")

# ── 2. Idempotencia ─────────────────────────────────────────
if ID_NUEVA in content:
    print(f"\n[2] [SKIP] La tarjeta '{ID_NUEVA}' ya existe")
    sys.exit(0)

# ── 3. Remover tarjeta vieja (si existe) ────────────────────
print(f"\n[3] Removiendo tarjeta vieja '{ID_VIEJA}' si existe...")
if ID_VIEJA not in content:
    print("    [INFO] No hay tarjeta vieja que remover")
else:
    idx = content.find(f'id="{ID_VIEJA}"')
    if idx == -1:
        print("    [WARN] No se encontro el id")
    else:
        inicio = content.rfind("<div", 0, idx)
        if inicio == -1:
            inicio = idx
        depth = 0
        i = inicio
        cierre = -1
        while i < len(content):
            if content[i:i+4] == "<div":
                depth += 1
                i += 4
            elif content[i:i+6] == "</div":
                depth -= 1
                if depth == 0:
                    cierre = i + 6
                    break
                i += 6
            else:
                i += 1
        if cierre > 0:
            bloque = content[inicio:cierre]
            if "Guia de certificados" in bloque or "Guía de certificados" in bloque:
                content = content[:inicio] + content[cierre:]
                print(f"    [OK] Tarjeta vieja eliminada ({len(bloque)} bytes)")
            else:
                print(f"    [WARN] El bloque no parece ser la tarjeta vieja")
        else:
            print("    [WARN] No se pudo cerrar el div")

# ── 4. Verificar URLs ──────────────────────────────────────
print(f"\n[4] Verificando URLs disponibles:")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django
django.setup()

from django.urls import reverse, NoReverseMatch

urls_ok = {}
candidatos = [
    ("corpus_concordancia",   "Concordancia (KWIC)",  "fa-search"),
    ("corpus_frecuencias",    "Frecuencias",          "fa-chart-bar"),
    ("pos_corpus",            "POS del corpus",       "fa-tags"),
    ("pos_demo",              "POS demo",             "fa-tag"),
    ("sintaxis:indice",       "Sintaxis",             "fa-sitemap"),
    ("redaccion_tecnicas",    "Tecnicas redaccion",   "fa-pen-fancy"),
]

for name, label, icon in candidatos:
    try:
        url = reverse(name)
        print(f"    [OK]   {name:<25} -> {url}")
        urls_ok[label] = (name, icon)
    except NoReverseMatch:
        print(f"    [FAIL] {name:<25}")

if len(urls_ok) < 2:
    print(f"\n[5] [FAIL] Muy pocas URLs resuelven: {list(urls_ok.keys())}")
    sys.exit(1)

# ── 5. Detectar bloque ────────────────────────────────────
bloque = None
for b in ["content", "panel", "main", "contenido"]:
    if f"{{% block {b} %}}" in content:
        bloque = b
        break

if not bloque:
    print(f"\n[5] [FAIL] No se encontro bloque")
    print(f"    Bloques detectados:")
    for m in re.finditer(r"{%\s*block\s+(\w+)", content):
        print(f"      - {m.group(1)}")
    sys.exit(1)

print(f"\n[5] Bloque: '{bloque}'")

# ── 6. Construir botones (solo URLs reales) ─────────────
botones_preferidos = ["Concordancia (KWIC)", "Frecuencias", "POS del corpus"]
botones = [b for b in botones_preferidos if b in urls_ok]

botones_html = "\n".join([
    f'''                    <a href="{{% url '{urls_ok[b][0]}' %}}" class="btn btn-sm btn-dark">
                        <i class="fas {urls_ok[b][1]}"></i> {b}
                    </a>'''
    for b in botones
])

# ── 7. Construir tarjeta contextual ───────────────────────
# Sin {# #} en f-string (usar <!-- -->)
tarjeta = f"""

    <div class="card mb-4 shadow-sm" id="{ID_NUEVA}"
         style="border: 1px solid #dee2e6; border-left: 4px solid #6c757d;">
        <div class="card-body">
            <div class="d-flex justify-content-between align-items-start mb-3">
                <div>
                    <p class="text-uppercase mb-1" style="font-size: 0.7rem; letter-spacing: 0.1em; color: #6c757d;">
                        Linguistica de corpus
                    </p>
                    <h5 class="mb-0" style="color: #212529;">
                        <i class="fas fa-database text-secondary"></i> Que es un corpus linguistico
                    </h5>
                </div>
                <span class="badge bg-dark rounded-0" style="font-size: 0.7rem;">
                    ~3900 items
                </span>
            </div>

            <p class="text-secondary mb-3" style="font-size: 0.9rem; line-height: 1.6;">
                Un <strong>corpus</strong> es un conjunto estructurado de textos reales
                (teorias, ejemplos, enunciados, flashcards) que sirve como <strong>base empirica</strong>
                para estudiar como funciona la lengua. En lugar de preguntar
                "como deberia decirse", el corpus responde "como se dice realmente" en miles de casos.
            </p>

            <!-- Composicion del corpus -->
            <div class="p-3 mb-3 rounded" style="background-color: #f8f9fa; border-left: 3px solid #6c757d;">
                <div class="text-uppercase mb-2" style="font-size: 0.7rem; color: #6c757d; letter-spacing: 0.05em;">
                    <i class="fas fa-layer-group"></i> Composicion actual
                </div>
                <div class="row g-2 text-center" style="font-size: 0.8rem;">
                    <div class="col-6 col-md-3">
                        <div class="p-2 bg-white rounded border">
                            <div style="font-size: 1.2rem; font-weight: 600; color: #212529;">3.915</div>
                            <div class="text-muted">items totales</div>
                        </div>
                    </div>
                    <div class="col-6 col-md-3">
                        <div class="p-2 bg-white rounded border">
                            <div style="font-size: 1.2rem; font-weight: 600; color: #212529;">8</div>
                            <div class="text-muted">fuentes</div>
                        </div>
                    </div>
                    <div class="col-6 col-md-3">
                        <div class="p-2 bg-white rounded border">
                            <div style="font-size: 1.2rem; font-weight: 600; color: #212529;">50</div>
                            <div class="text-muted">top palabras</div>
                        </div>
                    </div>
                    <div class="col-6 col-md-3">
                        <div class="p-2 bg-white rounded border">
                            <div style="font-size: 1.2rem; font-weight: 600; color: #212529;">2.254</div>
                            <div class="text-muted">"de" (la + frecuente)</div>
                        </div>
                    </div>
                </div>
                <p class="mb-0 mt-2 text-muted" style="font-size: 0.78rem;">
                    <strong>Fuentes:</strong> teoria, ejemplo, enunciado, respuesta esperada,
                    flashcard frente, flashcard reverso, etimologia regla, etimologia ejemplo.
                </p>
            </div>

            <!-- Herramientas disponibles -->
            <p class="text-secondary mb-2" style="font-size: 0.85rem;">
                <strong>Herramientas disponibles:</strong>
            </p>

            <div class="row g-2 mb-3" style="font-size: 0.85rem;">
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-secondary bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-search"></i> Concordancia (KWIC)
                        </div>
                        <p class="mb-1" style="font-size: 0.82rem;">
                            <strong>K</strong>ey <strong>W</strong>ord <strong>I</strong>n <strong>C</strong>ontext:
                            busca una palabra y muestra cada aparicion con las palabras vecinas.
                        </p>
                        <p class="mb-0 text-muted" style="font-size: 0.78rem;">
                            Util para ver <em>como se usa realmente</em> una palabra: colocaciones,
                            preposiciones que la acompanan, contextos tipicos.
                        </p>
                    </div>
                </div>
                <div class="col-12 col-md-6">
                    <div class="p-2 border-start border-2 border-secondary bg-light h-100">
                        <div class="text-uppercase mb-1" style="font-size: 0.7rem; color: #6c757d;">
                            <i class="fas fa-chart-bar"></i> Frecuencias
                        </div>
                        <p class="mb-1" style="font-size: 0.82rem;">
                            Tabla de las palabras mas usadas y su distribucion por fuente.
                        </p>
                        <p class="mb-0 text-muted" style="font-size: 0.78rem;">
                            Las palabras funcionales (<em>de, la, el, en, y, que</em>) dominan el top.
                            Detras aparecen palabras de contenido: <em>palabras, frente, reverso, espanol, lengua</em>.
                        </p>
                    </div>
                </div>
            </div>

            <div class="alert alert-light border mb-3" style="font-size: 0.82rem;">
                <strong><i class="fas fa-info-circle text-secondary"></i> Proximamente:</strong>
                <p class="mb-0 mt-1">
                    Estadisticas del corpus (longitud media, riqueza lexica, hapax) y
                    n-gramas (secuencias frecuentes de 2-3 palabras) estan en desarrollo.
                    De momento puedes explorar el corpus con <strong>KWIC</strong> y <strong>frecuencias</strong>.
                </p>
            </div>

            <hr style="margin: 1rem 0;">

            <p class="text-secondary mb-3" style="font-size: 0.82rem;">
                <i class="fas fa-lightbulb text-warning me-1"></i>
                <em>El corpus es la <strong>base empirica</strong> de todo lo que ves en la plataforma:
                las tecnicas, los ejercicios y las flashcards se nutren de estos ~3900 items.
                Si quieres saber <strong>como se usa una palabra en contexto real</strong>,
                empieza por KWIC.</em>
            </p>

            <div class="d-flex gap-2 flex-wrap">
{botones_html}
            </div>
        </div>
    </div>
"""

# ── 8. Insertar ─────────────────────────────────────────
marker = f"{{% block {bloque} %}}"
pos = content.find(marker)
pos_fin = pos + len(marker)
content = content[:pos_fin] + tarjeta + content[pos_fin:]

TPL.write_text(content, encoding="utf-8")
print(f"\n[6] [OK] Tarjeta insertada")
print(f"    Nuevo tamano: {len(content)} bytes")

# ── 9. manage.py check ──────────────────────────────────
print(f"\n[7] Verificando manage.py check:")
r = subprocess.run([sys.executable, "manage.py", "check"], capture_output=True, text=True)
if r.returncode != 0:
    print(f"    [FAIL] {r.stdout}")
    sys.exit(1)
print("    [OK] pasa")

# ── 10. Test client ─────────────────────────────────────
print(f"\n[8] Test client /corpus/:")
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
u, _ = User.objects.get_or_create(username="test_corpus_v2", defaults={"is_active": True})
u.set_password("Test1234!")
u.save()

c = Client()
c.login(username="test_corpus_v2", password="Test1234!")
r = c.get("/corpus/")
print(f"    /corpus/ -> {r.status_code}")

if r.status_code == 200:
    html = r.content.decode("utf-8", errors="replace")
    checks = {
        "tarjeta-corpus-info": ID_NUEVA in html,
        "explica KWIC": "KWIC" in html or "Key Word" in html,
        "explica frecuencias": "Frecuencias" in html or "frecuencias" in html,
        "menciona composicion": "3.915" in html or "3915" in html,
        "menciona 8 fuentes": "8" in html and "fuentes" in html.lower(),
        "boton KWIC": "Concordancia (KWIC)" in html,
        "boton frecuencias": ">Frecuencias<" in html or "Frecuencias</a>" in html,
    }
    for check, resultado in checks.items():
        print(f"    [{'OK' if resultado else 'FAIL'}] {check}")

u.delete()

print()
print("=" * 78)
print("*** TARJETA CONTEXTUAL INSTALADA ***")
print("=" * 78)
print()
print("SIGUIENTE: recarga http://127.0.0.1:8000/corpus/")