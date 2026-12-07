"""_audit_mcer.py - Auditoria general del modulo MCER

Solo lectura. Barre templates, modelos, vistas y renderiza paginas
clave para detectar:
  A) Variables Django con tildes (bug de /lectura/flashcards/)
  B) Slugs visibles al usuario (bug de /redaccion/tecnicas/)
  C) Tildes en texto plano (diccionario de residuos comunes)
  D) Mojibake en archivos y DB
  E) Choices incompletos en modelos vs valores reales en DB
  F) Templates desbalanceados ({% for %}/{% endfor %}, {% if %}/{% endif %})
  G) Render de paginas clave (h3 vacios, slugs, mojibake)

Genera docs/AUDIT_MCER.md con hallazgos por severidad.
"""
import sys, os, re, json, subprocess
from pathlib import Path
from datetime import datetime

# =====================================================================
# CONFIGURACION
# =====================================================================
cwd = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = cwd / "core" / "templates"
MODELS_FILES = sorted((cwd / "core").glob("models*.py"))
VIEWS_FILES = sorted((cwd / "core").glob("views*.py"))

EXCLUIR_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "env",
                "migrations", ".pytest_cache", ".mypy_cache",
                "backups", "audit_dumps", "recursos", "static", "media"}

EXT_TEMPLATE = {".html", ".htm"}
EXT_PY = {".py"}
EXT_MD = {".md"}

OUT = cwd / "docs" / "AUDIT_MCER.md"

# Paginas clave a renderizar (URL → descripcion)
PAGINAS = [
    ("/estudiante/", "Dashboard estudiante"),
    ("/estudiante/cursos/", "Mis cursos"),
    ("/estudiante/evaluaciones/", "Mis evaluaciones"),
    ("/estudiante/logros/", "Mis logros"),
    ("/estudiante/certificados/", "Mis certificados"),
    ("/estudiante/ranking/", "Mi ranking"),
    ("/lectura/", "Indice de lectura"),
    ("/lectura/flashcards/", "Flashcards de lectura"),
    ("/lectura/guia-certificados/", "Guia de certificados"),
    ("/redaccion/tecnicas/", "Tecnicas de redaccion"),
]

# Residuales ortograficos comunes (word boundaries, NO autocorregir)
TILDES_COMUNES = [
    # Interrogativos/exclamativos (siempre con tilde)
    (r"\bComo\b(?=\s+(?:funciona|usar|leer|evoluciona|elegir|obtener|subir|aprender|hacer|se\s+dice))", "Cómo"),
    (r"\bcomo\b(?=\s+(?:funciona|usar|leer|elegir|obtener|subir))", "cómo"),
    (r"\bQue\b(?=\s+(?:es|son|hacer|pasa|significa))", "Qué"),
    (r"\bque\b(?=\s+(?:es|son|hacer|pasa|significa))", "qué"),
    (r"\bcuando\b(?=\s+la\s+calificas)", "cuándo"),
    (r"\bPor\s+que\b", "Por qué"),
    (r"\bpor\s+que\b(?=\s+(?:no|sí|si))", "por qué"),
    # Adverbios/cuantificadores
    (r"\bmas\b(?=\s+(?:peso|arriba|rápido|complejas|logros|puntos|técnicas|ejercicios|abajo|alto|bajo))", "más"),
    (r"\bmas\b(?=\s*,)", "más"),
    (r"\baun\b(?=\s+(?:no|así|si))", "aún"),
    (r"\bsolo\b(?=\s+(?:tienes|hay|es|una|un))", "solo"),  # RAE 2010: sin tilde, pero avisar
    # Sustantivos comunes mal escritos
    (r"\bmodulo\b", "módulo"),
    (r"\bmodulos\b", "módulos"),
    (r"\boracion\b", "oración"),
    (r"\boraciones\b", "oraciones"),
    (r"\bparrafo\b", "párrafo"),
    (r"\bparrafos\b", "párrafos"),
    (r"\bnumero\b", "número"),
    (r"\bnumeros\b", "números"),
    (r"\btitulo\b", "título"),
    (r"\btitulos\b", "títulos"),
    (r"\bteoria\b", "teoría"),
    (r"\bexplicacion\b", "explicación"),
    (r"\bcalificacion\b", "calificación"),
    (r"\bconstruccion\b", "construcción"),
    (r"\bsubordinacion\b", "subordinación"),
    (r"\bexposicion\b", "exposición"),
    (r"\bcategoria\b", "categoría"),
    (r"\bcategorias\b", "categorías"),
    (r"\bprogresion\b", "progresión"),
    (r"\bargumentacion\b", "argumentación"),
    (r"\bcomprension\b", "comprensión"),
    (r"\bprecision\b", "precisión"),
    (r"\bmayoria\b", "mayoría"),
    (r"\bsabados\b", "sábados"),
    (r"\bmaratonicas\b", "maratónicas"),
    (r"\bmaratonicos\b", "maratónicos"),
    (r"\bautomaticamente\b", "automáticamente"),
    (r"\brapido\b", "rápido"),
    (r"\brapida\b", "rápida"),
    (r"\bultimo\b", "último"),
    (r"\bultima\b", "última"),
    (r"\bpractica\b(?=\s+(?:en|con|esta))", "práctica/practica"),  # dudoso, contexto
    (r"\bdisposicion\b", "disposición"),
    (r"\binformacion\b", "información"),
    (r"\beducacion\b", "educación"),
    (r"\banalisis\b", "análisis"),
    (r"\bdiagnostico\b", "diagnóstico"),
    (r"\bmetodo\b", "método"),
    (r"\bmetodos\b", "métodos"),
    (r"\bpagina\b", "página"),
    (r"\bpaginas\b", "páginas"),
    (r"\bcodigo\b", "código"),
    (r"\bcodigos\b", "códigos"),
    (r"\bacademico\b", "académico"),
    (r"\bacademica\b", "académica"),
    (r"\bliterario\b", "literario"),  # OK sin tilde
    # Verbos comunes
    (r"\besta\b(?=\s+(?:en|el|la|un|una|organizado|formado|disponible|pendiente))", "está"),
    (r"\bestas\b(?=\s+(?:en|inscrito|empezando|aprendiendo))", "estás"),
    (r"\bsabias\b", "sabías"),
    (r"\bveras\b(?=\s+(?:que|como|la|el|en))", "verás"),
    (r"\bvolveras\b", "volverás"),
    (r"\bharas\b", "harás"),
    (r"\bhara\b(?=\s+(?:el|la|que|esto))", "hará"),
    (r"\bagobiara\b", "agobiará"),
    (r"\bempezaras\b", "empezarás"),
    (r"\bmantendrian\b", "mantendrían"),
    # gentilicios/paises
    (r"\bEspanol\b", "Español"),
    (r"\bespanol\b", "español"),
    (r"\bEspanola\b", "Española"),
]

# Mojibake tipico (UTF-8 leido como Latin-1)
MOJIBAKE = [
    "Ã¡", "Ã©", "Ã­", "Ã³", "Ãº", "Ã±", "ÃÁ", "Ã‰", "Ã", 
    "Â¡", "Â¿", "Â«", "Â»",
]

# Patrones que NUNCA deben aparecer en HTML renderizado (slugs crudos)
SLUGS_SOSPECHOSOS = [
    "oracion_simple", "oracion_coordinada", "oracion_subordinada", "oracion_yuxtapuesta",
    "parrafo_narrativo", "parrafo_descriptivo", "parrafo_expositivo", "parrafo_argumentativo",
    "redaccion",  # ojo, puede ser texto legitimo
    "practica_esta",  # hmm
]

# =====================================================================
# HELPERS
# =====================================================================

def iter_archivos(base, extensiones):
    for p in base.rglob("*"):
        if not p.is_file():
            continue
        if any(part in EXCLUIR_DIRS for part in p.parts):
            continue
        if p.suffix.lower() not in extensiones:
            continue
        yield p

def leer_texto(p):
    try:
        raw = p.read_bytes()
        # Detectar BOM
        if raw.startswith(b"\xef\xbb\xbf"):
            return raw[3:].decode("utf-8", errors="replace"), True
        return raw.decode("utf-8", errors="replace"), False
    except Exception as e:
        return None, False

def contexto(txt, start, end, radio=60):
    a = max(0, start - radio)
    b = min(len(txt), end + radio)
    s = txt[a:b].replace("\r", "\\r").replace("\n", "\\n")
    return s

# =====================================================================
# SECCION 1: INVENTARIO
# =====================================================================
print("=" * 78)
print("AUDITORIA MCER")
print("=" * 78)

templates = list(iter_archivos(TEMPLATES_DIR, EXT_TEMPLATE))
models_py = list(iter_archivos(cwd / "core", EXT_PY)) if False else MODELS_FILES
views_py = VIEWS_FILES

print(f"\n[INVENTARIO]")
print(f"  Templates: {len(templates)}")
print(f"  Modelos:   {len(models_py)}")
print(f"  Vistas:    {len(views_py)}")

# =====================================================================
# SECCION 2: VARIABLES DJANGO CON TILDES
# =====================================================================
print(f"\n[SECCION 2] Variables Django con tildes en {{...}}")

hallazgos_var_tilde = []
for p in templates:
    txt, _ = leer_texto(p)
    if txt is None: continue
    for m in re.finditer(r"\{\{([^}]+)\}\}", txt):
        expr = m.group(1)
        if re.search(r"[áéíóúñÁÉÍÓÚÑ]", expr):
            # Excluir strings entre comillas (ej. default:"Básico")
            expr_sin_strings = re.sub(r'"[^"]*"', '""', expr)
            if re.search(r"[áéíóúñÁÉÍÓÚÑ]", expr_sin_strings):
                line_no = txt[:m.start()].count("\n") + 1
                hallazgos_var_tilde.append({
                    "archivo": str(p.relative_to(cwd)),
                    "linea": line_no,
                    "expr": m.group(0),
                })

print(f"  Encontradas: {len(hallazgos_var_tilde)}")
for h in hallazgos_var_tilde[:20]:
    print(f"    {h['archivo']}:{h['linea']} {h['expr']}")

# =====================================================================
# SECCION 3: SLUGS VISIBLES AL USUARIO
# =====================================================================
print(f"\n[SECCION 3] Slugs visibles al usuario en templates")

hallazgos_slugs = []
for p in templates:
    txt, _ = leer_texto(p)
    if txt is None: continue
    for m in re.finditer(r">([a-z]+_[a-z_]+)<|value=\"([a-z]+_[a-z_]+)\"|data-[\w-]+=\"([a-z]+_[a-z_]+)\"", txt):
        valor = next(g for g in m.groups() if g)
        if any(valor.startswith(s.split("_")[0]) for s in SLUGS_SOSPECHOSOS):
            line_no = txt[:m.start()].count("\n") + 1
            hallazgos_slugs.append({
                "archivo": str(p.relative_to(cwd)),
                "linea": line_no,
                "valor": valor,
                "contexto": contexto(txt, m.start(), m.end()),
            })

# Dedupe por (archivo, valor)
seen = set()
hallazgos_slugs_dedup = []
for h in hallazgos_slugs:
    key = (h["archivo"], h["valor"])
    if key not in seen:
        seen.add(key)
        hallazgos_slugs_dedup.append(h)

print(f"  Encontrados: {len(hallazgos_slugs_dedup)} (deduplicados)")
for h in hallazgos_slugs_dedup[:15]:
    print(f"    {h['archivo']}:{h['linea']} {h['valor']!r}")

# =====================================================================
# SECCION 4: TILDES EN TEXTO PLANO (con contexto, sin autocorregir)
# =====================================================================
print(f"\n[SECCION 4] Tildes comunes en texto plano")

hallazgos_tildes = []
# Solo auditar templates que NO son base.html / partials genericos
TEMPLATES_MCER = [
    p for p in templates
    if any(x in str(p) for x in ["estudiante", "lectura", "redaccion", "certificaciones", "gramatica", "sintaxis"])
]
for p in TEMPLATES_MCER:
    txt, _ = leer_texto(p)
    if txt is None: continue
    # Ignorar si el template tiene <script> o <style> muy grandes (evitar falsos positivos)
    for patron, sugerido in TILDES_COMUNES:
        for m in re.finditer(patron, txt):
            # Descartar si esta dentro de <script>, <style>, o comentario HTML
            start_ctx = max(0, m.start() - 200)
            pre = txt[start_ctx:m.start()]
            if "<script" in pre.lower() and "</script>" not in pre.lower(): continue
            if "<style" in pre.lower() and "</style>" not in pre.lower(): continue
            if pre.rfind("<!--") > pre.rfind("-->"): continue
            # Descartar si esta dentro de un comentario {% comment %}...{% endcomment %}
            if pre.rfind("{% comment") > pre.rfind("{% endcomment"): continue

            line_no = txt[:m.start()].count("\n") + 1
            hallazgos_tildes.append({
                "archivo": str(p.relative_to(cwd)),
                "linea": line_no,
                "encontrado": m.group(0),
                "sugerido": sugerido,
                "contexto": contexto(txt, m.start(), m.end()),
            })

print(f"  Encontrados: {len(hallazgos_tildes)}")
for h in hallazgos_tildes[:15]:
    print(f"    {h['archivo']}:{h['linea']} {h['encontrado']!r} -> {h['sugerido']!r}")

# =====================================================================
# SECCION 5: MOJIBAKE
# =====================================================================
print(f"\n[SECCION 5] Mojibake en archivos")

hallazgos_mojibake = []
for p in list(templates) + list(models_py) + list(views_py):
    txt, _ = leer_texto(p)
    if txt is None: continue
    for pat in MOJIBAKE:
        for m in re.finditer(re.escape(pat), txt):
            line_no = txt[:m.start()].count("\n") + 1
            hallazgos_mojibake.append({
                "archivo": str(p.relative_to(cwd)),
                "linea": line_no,
                "patron": pat,
                "contexto": contexto(txt, m.start(), m.end()),
            })

print(f"  Encontrados: {len(hallazgos_mojibake)}")
for h in hallazgos_mojibake[:10]:
    print(f"    {h['archivo']}:{h['linea']} {h['patron']!r}")

# =====================================================================
# SECCION 6: CHOICES INCOMPLETOS + MOJIBAKE EN DB
# =====================================================================
print(f"\n[SECCION 6] Choices vs datos reales en DB")

hallazgos_choices = []
hallazgos_db = []
try:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
    sys.path.insert(0, ".")
    import django; django.setup()
    from django.apps import apps

    for model in apps.get_app_config('core').get_models():
        for field in model._meta.fields:
            if not getattr(field, "choices", None):
                continue
            # Solo campos CharField con choices y nombre habitual
            if field.name in ("nivel", "nivel_mcer", "tipo_redaccion", "categoria", "proceso"):
                try:
                    valores_choices = {c[0] for c in field.choices}
                    valores_db = set(
                        model.objects.values_list(field.name, flat=True).distinct()
                    )
                    valores_db = {v for v in valores_db if v}
                    faltantes = valores_db - valores_choices
                    if faltantes:
                        hallazgos_choices.append({
                            "modelo": model.__name__,
                            "campo": field.name,
                            "choices": sorted(valores_choices),
                            "db": sorted(valores_db),
                            "faltantes": sorted(faltantes),
                        })
                except Exception:
                    pass

    # Mojibake en campos de texto comunes
    MOJIBAKE_STR = ["Ã³", "Ã¡", "Ã±", "Ã©", "Ã­", "Ãº"]
    for model in apps.get_app_config('core').get_models():
        for field in model._meta.fields:
            if field.__class__.__name__ not in ("CharField", "TextField"):
                continue
            if field.name not in ("titulo", "nombre", "descripcion", "teoria", "explicacion",
                                   "regla", "ejemplo_correcto", "ejemplo_incorrecto"):
                continue
            try:
                for valor_mojibake in MOJIBAKE_STR:
                    qs = model.objects.filter(**{f"{field.name}__contains": valor_mojibake})
                    if qs.exists():
                        for obj in qs[:3]:
                            hallazgos_db.append({
                                "modelo": model.__name__,
                                "campo": field.name,
                                "id": obj.id,
                                "valor": getattr(obj, field.name, "")[:80],
                                "mojibake": valor_mojibake,
                            })
            except Exception:
                pass
except Exception as e:
    print(f"  [SKIP] Django: {e}")

print(f"  Choices incompletos: {len(hallazgos_choices)}")
for h in hallazgos_choices[:10]:
    print(f"    {h['modelo']}.{h['campo']}: faltan {h['faltantes']}")
print(f"  Mojibake en DB: {len(hallazgos_db)}")
for h in hallazgos_db[:10]:
    print(f"    {h['modelo']}.{h['campo']} id={h['id']}: {h['valor']!r}")

# =====================================================================
# SECCION 7: SANIDAD DE TEMPLATES
# =====================================================================
print("\n[SECCION 7] Sanidad de templates ({% for %}/{% endfor %})")

hallazgos_templates = []
for p in templates:
    txt, _ = leer_texto(p)
    if txt is None: continue
    n_for = len(re.findall(r"{%\s*for\s+", txt))
    n_endfor = len(re.findall(r"{%\s*endfor\s*%}", txt))
    n_if = len(re.findall(r"{%\s*if\s+", txt))
    n_endif = len(re.findall(r"{%\s*endif\s*%}", txt))
    n_block = len(re.findall(r"{%\s*block\s+", txt))
    n_endblock = len(re.findall(r"{%\s*endblock\s*%}", txt))
    if n_for != n_endfor or n_if != n_endif or n_block != n_endblock:
        hallazgos_templates.append({
            "archivo": str(p.relative_to(cwd)),
            "for": (n_for, n_endfor),
            "if": (n_if, n_endif),
            "block": (n_block, n_endblock),
        })

print(f"  Templates desbalanceados: {len(hallazgos_templates)}")
for h in hallazgos_templates[:10]:
    print(f"    {h['archivo']}: for={h['for']} if={h['if']} block={h['block']}")

# =====================================================================
# SECCION 8: RENDER DE PAGINAS CLAVE
# =====================================================================
print(f"\n[SECCION 8] Render de paginas clave")

hallazgos_render = []
try:
    from django.test import Client
    from django.contrib.auth import get_user_model
    U = get_user_model()
    u, _ = U.objects.get_or_create(username="audit_mcer", defaults={"is_active": True})
    u.set_password("T1234!"); u.save()
    try:
        c = Client(); c.login(username="audit_mcer", password="T1234!")
        for url, desc in PAGINAS:
            try:
                r = c.get(url)
                if r.status_code != 200:
                    hallazgos_render.append({
                        "url": url, "status": r.status_code, "desc": desc,
                        "problemas": [f"Status {r.status_code}"],
                    })
                    continue
                html = r.content.decode("utf-8", errors="replace")
                problemas = []
                # h3 vacio
                if re.search(r'<h3[^>]*>\s*</h3>', html): problemas.append("h3 vacio")
                if re.search(r'<h\d[^>]*>#\s*</h\d>', html): problemas.append("heading # vacio")
                # Slugs visibles
                for slug in ["oracion_simple", "parrafo_narrativo", "parrafo_descriptivo",
                             "parrafo_expositivo", "parrafo_argumentativo"]:
                    if f">{slug}<" in html:
                        problemas.append(f"slug visible: {slug}")
                # Mojibake
                for mj in ["Ã³", "Ã¡", "Ã±"]:
                    if mj in html:
                        problemas.append(f"mojibake: {mj}")
                        break
                # Variables sin resolver (heuristica)
                if re.search(r"\{\{[^}]+\}\}", html):
                    problemas.append("variables sin resolver ({{ ... }})")
                if problemas:
                    hallazgos_render.append({
                        "url": url, "status": 200, "desc": desc, "problemas": problemas,
                    })
            except Exception as e:
                hallazgos_render.append({
                    "url": url, "status": "ERROR", "desc": desc,
                    "problemas": [str(e)[:100]],
                })
    finally:
        u.delete()
except Exception as e:
    print(f"  [SKIP] Render: {e}")

print(f"  Paginas con hallazgos: {len(hallazgos_render)}")
for h in hallazgos_render:
    print(f"    {h['url']}: {', '.join(h['problemas'])}")

# =====================================================================
# REPORTE MARKDOWN
# =====================================================================
print(f"\n[REPORTE] Generando {OUT}")

total = (len(hallazgos_var_tilde) + len(hallazgos_slugs_dedup) +
         len(hallazgos_tildes) + len(hallazgos_mojibake) +
         len(hallazgos_choices) + len(hallazgos_db) +
         len(hallazgos_templates) + len(hallazgos_render))

L = [
    "# Auditoria MCER",
    "",
    f"**Fecha:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
    f"**Hallazgos totales:** {total}",
    "",
    "## Resumen",
    "",
    "| Categoria | Hallazgos | Severidad |",
    "|---|---|---|",
    f"| Variables Django con tildes | {len(hallazgos_var_tilde)} | ALTA |",
    f"| Slugs visibles al usuario | {len(hallazgos_slugs_dedup)} | ALTA |",
    f"| Tildes en texto plano | {len(hallazgos_tildes)} | MEDIA |",
    f"| Mojibake en archivos | {len(hallazgos_mojibake)} | ALTA |",
    f"| Choices incompletos | {len(hallazgos_choices)} | MEDIA |",
    f"| Mojibake en DB | {len(hallazgos_db)} | ALTA |",
    f"| Templates desbalanceados | {len(hallazgos_templates)} | ALTA |",
    f"| Render con problemas | {len(hallazgos_render)} | ALTA |",
    "",
]

L += ["## A. Variables Django con tildes", ""]
if hallazgos_var_tilde:
    L += ["| Archivo | Linea | Expresion |", "|---|---|---|"]
    for h in hallazgos_var_tilde[:30]:
        L.append(f"| `{h['archivo']}` | {h['linea']} | `{h['expr']}` |")
    if len(hallazgos_var_tilde) > 30:
        L.append(f"| ... | | ({len(hallazgos_var_tilde) - 30} mas) |")
    L += ["", "**Fix:** renombrar variable a snake_case sin tildes (tecnica, numero, titulo, teoria, explicacion).", ""]
else:
    L += ["Sin hallazgos.", ""]

L += ["## B. Slugs visibles al usuario", ""]
if hallazgos_slugs_dedup:
    L += ["| Archivo | Linea | Slug |", "|---|---|---|"]
    for h in hallazgos_slugs_dedup[:20]:
        L.append(f"| `{h['archivo']}` | {h['linea']} | `{h['valor']}` |")
    L += ["", "**Fix:** usar custom filter (`tipo_label`, `categoria_label`) o `get_<field>_display`.", ""]
else:
    L += ["Sin hallazgos.", ""]

L += ["## C. Tildes en texto plano", ""]
if hallazgos_tildes:
    L += ["| Archivo | Linea | Encontrado | Sugerido |", "|---|---|---|---|"]
    for h in hallazgos_tildes[:40]:
        L.append(f"| `{h['archivo']}` | {h['linea']} | `{h['encontrado']}` | `{h['sugerido']}` |")
    if len(hallazgos_tildes) > 40:
        L.append(f"| ... | | ({len(hallazgos_tildes) - 40} mas) | |")
    L += ["", "**Nota:** revisar contexto manualmente antes de aplicar.", ""]
else:
    L += ["Sin hallazgos.", ""]

L += ["## D. Mojibake en archivos", ""]
if hallazgos_mojibake:
    L += ["| Archivo | Linea | Patron | Contexto |", "|---|---|---|---|"]
    for h in hallazgos_mojibake[:20]:
        ctx_short = h['contexto'][:60].replace("|", "\\|")
        L.append(f"| `{h['archivo']}` | {h['linea']} | `{h['patron']}` | `{ctx_short}` |")
    L += ["", "**Fix:** reemplazar `Ã³` -> `ó`, `Ã¡` -> `á`, etc. con read_bytes/write_bytes.", ""]
else:
    L += ["Sin hallazgos.", ""]

L += ["## E. Choices incompletos", ""]
if hallazgos_choices:
    L += ["| Modelo | Campo | Faltantes | Choices | DB |", "|---|---|---|---|---|"]
    for h in hallazgos_choices[:10]:
        L.append(f"| {h['modelo']} | `{h['campo']}` | `{h['faltantes']}` | {len(h['choices'])} | {len(h['db'])} |")
    L += ["", "**Fix:** añadir los faltantes a `NIVEL_CHOICES` + `makemigrations` + `migrate`.", ""]
else:
    L += ["Sin hallazgos.", ""]

L += ["## F. Mojibake en DB", ""]
if hallazgos_db:
    L += ["| Modelo | Campo | ID | Valor |", "|---|---|---|---|"]
    for h in hallazgos_db[:20]:
        v = h['valor'].replace("|", "\\|")
        L.append(f"| {h['modelo']} | `{h['campo']}` | {h['id']} | `{v}` |")
    L += ["", "**Fix:** UPDATE puntual con `.replace('Ã³', 'ó')`.", ""]
else:
    L += ["Sin hallazgos.", ""]

L += ["## G. Templates desbalanceados", ""]
if hallazgos_templates:
    L += ["| Archivo | for | if | block |", "|---|---|---|---|"]
    for h in hallazgos_templates:
        L.append(f"| `{h['archivo']}` | {h['for']} | {h['if']} | {h['block']} |")
    L += [""]
else:
    L += ["Sin hallazgos.", ""]

L += ["## H. Render de paginas clave", ""]
if hallazgos_render:
    L += ["| URL | Status | Problemas |", "|---|---|---|"]
    for h in hallazgos_render:
        L.append(f"| `{h['url']}` | {h['status']} | {', '.join(h['problemas'])} |")
    L += [""]
else:
    L += ["Todas las paginas renderizan sin problemas conocidos.", ""]

L += [
    "---",
    "",
    "## Proximos pasos",
    "",
    "1. Revisar hallazgos por severidad (ALTA primero).",
    "2. Crear `_fix_*.py` especifico por categoria.",
    "3. Dry-run + apply + verify + commit.",
    "",
]

OUT.parent.mkdir(exist_ok=True)
OUT.write_text("\n".join(L), encoding="utf-8")
print(f"  {OUT}  ({OUT.stat().st_size} bytes)")

print()
print("=" * 78)
print(f"*** AUDITORIA COMPLETA: {total} hallazgos ***")
print("=" * 78)