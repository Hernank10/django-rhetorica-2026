"""
DIAGNOSTICO DE TILDES Y REDACCION - TARJETAS CONTEXTUALES
Solo lectura. No modifica nada.

Escanea todos los templates con id="tarjeta-*", extrae el texto visible
y aplica 4 categorias de checks:
  - ALTA: palabras clave sin tilde
  - MEDIA: que/como mal + signos faltantes
  - BAJA: espaciado y puntuacion menor

Genera:
  docs/AUDIT_TARJETAS_v1.md
"""
import os
import re
import sys
import html
from datetime import datetime
from pathlib import Path

print("=" * 78)
print("DIAGNOSTICO DE TILDES Y REDACCION - TARJETAS")
print("=" * 78)

# ══════════════════════════════════════════════════════════════════
# [1] Escanear templates con id="tarjeta-*"
# ══════════════════════════════════════════════════════════════════
print("\n[1] Escaneando templates con tarjetas...")

def extraer_tarjetas(html_str):
    """Extrae el contenido de cada <div id='tarjeta-X'>...</div>."""
    tarjetas = []
    for m in re.finditer(r'id="(tarjeta-[^"]+)"', html_str):
        card_id = m.group(1)
        # Retroceder al <div que abre
        inicio = html_str.rfind("<div", 0, m.start())
        if inicio == -1:
            continue
        # Contar divs hasta cerrar
        depth = 0
        i = inicio
        cierre = -1
        while i < len(html_str):
            if html_str[i:i+4] == "<div":
                depth += 1
                i += 4
            elif html_str[i:i+6] == "</div":
                depth -= 1
                if depth == 0:
                    cierre = i + 6
                    break
                i += 6
            else:
                i += 1
        if cierre > 0:
            tarjetas.append((card_id, html_str[inicio:cierre]))
    return tarjetas

def extraer_texto(html_card):
    """Extrae texto visible del HTML (sin tags, sin scripts/styles)."""
    txt = html_card
    txt = re.sub(r"<script[^>]*>.*?</script>", "", txt, flags=re.DOTALL)
    txt = re.sub(r"<style[^>]*>.*?</style>", "", txt, flags=re.DOTALL)
    txt = re.sub(r"<!--.*?-->", "", txt, flags=re.DOTALL)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = html.unescape(txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt

templates = {}
for tpl in Path("core/templates").rglob("*.html"):
    try:
        src = tpl.read_text(encoding="utf-8", errors="replace")
        cards = extraer_tarjetas(src)
        if cards:
            rel = str(tpl.relative_to("core/templates")).replace("\\", "/")
            templates[rel] = [(cid, extraer_texto(body)) for cid, body in cards]
    except Exception:
        pass

total_tarjetas = sum(len(v) for v in templates.values())
print(f"    Templates: {len(templates)}")
print(f"    Tarjetas:  {total_tarjetas}")

# ══════════════════════════════════════════════════════════════════
# [2] Checks
# ══════════════════════════════════════════════════════════════════

# --- ALTA: palabras clave sin tilde ---
PALABRAS_ALTA = {
    "catalogo": "catálogo", "catalogos": "catálogos",
    "grafico": "gráfico", "grafica": "gráfica", "graficos": "gráficos", "graficas": "gráficas",
    "pagina": "página", "paginas": "páginas",
    "boton": "botón",
    "seccion": "sección",
    "opcion": "opción",
    "informacion": "información",
    "educacion": "educación",
    "revision": "revisión",
    "repeticion": "repetición",
    "seleccion": "selección",
    "coleccion": "colección",
    "tecnica": "técnica", "tecnicas": "técnicas",
    "metrica": "métrica", "metricas": "métricas",
    "academico": "académico", "academica": "académica",
    "analisis": "análisis",
    "diagnostico": "diagnóstico",
    "publico": "público", "publica": "pública",
    "automatico": "automático", "automatica": "automática",
    "basico": "básico", "basica": "básica",
    "tipico": "típico", "tipica": "típica",
    "logico": "lógico", "logica": "lógica",
    "rapido": "rápido", "rapida": "rápida",
    "facil": "fácil", "dificil": "difícil",
    "tambien": "también", "asi": "así", "aqui": "aquí",
    "despues": "después", "ademas": "además", "quizas": "quizás",
    "proximo": "próximo", "proxima": "próxima",
    "numero": "número", "numeros": "números",
    "codigo": "código", "codigos": "códigos",
    "unico": "único", "unica": "única",
    "dia": "día", "dias": "días",
    "sabado": "sábado", "sabados": "sábados",
    "manana": "mañana",
    "ultima": "última", "ultimas": "últimas",
    "ultimo": "último", "ultimos": "últimos",
    "verificacion": "verificación",
    "certificacion": "certificación",
    "formacion": "formación",
    "accion": "acción",
    "correccion": "corrección",
    "funcion": "función",
    "sesion": "sesión",
    "reaccion": "reacción",
    "racion": "ración",
    "introduccion": "introducción",
    "explicacion": "explicación",
    "solucion": "solución",
    "atencion": "atención",
    "instruccion": "instrucción",
    "instrucciones": "instrucciones",  # correct
    "anade": "añade", "anadir": "añadir",
    "espanol": "español",
    "aleman": "alemán",
    "ingles": "inglés",
    "frances": "francés",
    "andaluz": "andaluz",  # correct
}

# --- MEDIA: qué/cómo/cuál en contexto interrogativo ---
PREGUNTAS_QUE = [
    (r"\bQue\s+es\b", "Qué es"),
    (r"\bQue\s+son\b", "Qué son"),
    (r"\bQue\s+significa\b", "Qué significa"),
    (r"\bQue\s+hace\b", "Qué hace"),
    (r"\bQue\s+mide\b", "Qué mide"),
    (r"\bQue\s+evalua\b", "Qué evalúa"),
    (r"\bQue\s+incluye\b", "Qué incluye"),
    (r"\bQue\s+veras\b", "Qué verás"),
    (r"\bQue\s+prioriza\b", "Qué prioriza"),
    (r"\bQue\s+actualiza\b", "Qué actualiza"),
    (r"\bQue\s+dimensiones\b", "Qué dimensiones"),
    (r"\bQue\s+quiere\s+decir\b", "Qué quiere decir"),
    (r"\bQue\s+4\s+dimensiones\b", "Qué 4 dimensiones"),
    (r"\bQue\s+cada\b", "Que cada"),  # conjunction, no accent - skip
]

PREGUNTAS_COMO = [
    (r"\bComo\s+leer\b", "Cómo leer"),
    (r"\bComo\s+usar\b", "Cómo usar"),
    (r"\bComo\s+elegir\b", "Cómo elegir"),
    (r"\bComo\s+aprovechar\b", "Cómo aprovechar"),
    (r"\bComo\s+funciona\b", "Cómo funciona"),
    (r"\bComo\s+subir\b", "Cómo subir"),
    (r"\bComo\s+ganar\b", "Cómo ganar"),
    (r"\bComo\s+se\s+hace\b", "Cómo se hace"),
    (r"\bComo\s+se\s+lee\b", "Cómo se lee"),
    (r"\bComo\s+se\s+interpreta\b", "Cómo se interpreta"),
    (r"\bComo\s+se\s+usa\b", "Cómo se usa"),
    (r"\bComo\s+se\s+calcula\b", "Cómo se calcula"),
    (r"\bComo\s+se\s+mide\b", "Cómo se mide"),
    (r"\bComo\s+aprovechar\b", "Cómo aprovechar"),
    (r"\bComo\s+empieza\b", "Cómo empieza"),
    (r"\bComo\s+evoluciona\b", "Cómo evoluciona"),
]

PREGUNTAS_CUAL = [
    (r"\bCual\s+es\b", "Cuál es"),
    (r"\bCuales\s+son\b", "Cuáles son"),
]

# --- BAJA: espaciado y puntuacion ---
BAJA_PATTERNS = [
    (r"\s+,", ",", "espacio antes de coma"),
    (r"\s+\.", ".", "espacio antes de punto"),
    (r"\s+;", ";", "espacio antes de punto y coma"),
    (r"\s+:", ":", "espacio antes de dos puntos"),
    (r" {2,}", " ", "doble espacio"),
    (r"\.\.\.", "…", "... en lugar de …"),
    (r"\(\s+", "(", "espacio tras parentesis apertura"),
    (r"\s+\)", ")", "espacio antes de parentesis cierre"),
]

# --- Signos ¿ ¡ faltantes ---
SIGNOS_PATTERN = [
    (r"(?<!¿)\b[Pp]or\s+[Qq]ue\b[^?]*\?", "¿Por qué...?"),  # aproximado
    (r"(?<!¿)\b[Cc]omo\b[^?]*\?", "¿Cómo...?"),
]

# ══════════════════════════════════════════════════════════════════
# [3] Aplicar checks por tarjeta
# ══════════════════════════════════════════════════════════════════
print("\n[2] Analizando cada tarjeta...")

def check_palabras(texto):
    hits = []
    for palabra, correcta in PALABRAS_ALTA.items():
        # Buscar palabra exacta (word boundary), sin acento
        pat = r"\b" + re.escape(palabra) + r"\b"
        for m in re.finditer(pat, texto, re.IGNORECASE):
            # Excluir si ya tiene acento (no aplica, es sin acento)
            context = texto[max(0, m.start()-30):m.end()+30]
            hits.append((palabra, correcta, context.strip()))
    return hits

def check_preguntas(texto):
    hits = []
    for pat, repl in PREGUNTAS_QUE + PREGUNTAS_COMO + PREGUNTAS_CUAL:
        for m in re.finditer(pat, texto):
            context = texto[max(0, m.start()-20):m.end()+40]
            hits.append((m.group(0), repl, context.strip()))
    return hits

def check_espaciado(texto):
    hits = []
    for pat, repl, desc in BAJA_PATTERNS:
        for m in re.finditer(pat, texto):
            if m.group(0) == repl:
                continue
            context = texto[max(0, m.start()-20):m.end()+20]
            hits.append((desc, m.group(0), repl, context.strip()))
    return hits

def check_signos(texto):
    hits = []
    # Detectar "?" sin "¿" al inicio de la oracion
    for m in re.finditer(r"[^¿?]*\?", texto):
        fragment = m.group(0)
        if "¿" not in fragment and len(fragment.strip()) > 3:
            # Buscar inicio de oracion (ultimo . o ? o ! o inicio)
            inicio_oracion = 0
            for i, ch in enumerate(fragment):
                if ch in ".?!":
                    inicio_oracion = i + 1
            hits.append((fragment.strip()[:60], "¿" + fragment.strip()[:60]))
    return hits

# ══════════════════════════════════════════════════════════════════
# [4] Procesar todas las tarjetas
# ══════════════════════════════════════════════════════════════════
RESULTADOS = []

for tpl, cards in sorted(templates.items()):
    for card_id, texto in cards:
        if not texto:
            continue
        alta = check_palabras(texto)
        media = check_preguntas(texto)
        baja = check_espaciado(texto)
        signos = check_signos(texto)

        if alta or media or baja or signos:
            RESULTADOS.append({
                "template": tpl,
                "card_id": card_id,
                "alta": alta,
                "media": media,
                "baja": baja,
                "signos": signos,
                "palabras": len(texto.split()),
            })

# ══════════════════════════════════════════════════════════════════
# [5] Reporte en consola
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("RESUMEN POR TARJETA")
print("=" * 78)

total_alta = total_media = total_baja = total_signos = 0

for r in RESULTADOS:
    n_alta = len(r["alta"])
    n_media = len(r["media"])
    n_baja = len(r["baja"])
    n_signos = len(r["signos"])
    total_alta += n_alta
    total_media += n_media
    total_baja += n_baja
    total_signos += n_signos

    if n_alta + n_media + n_baja + n_signos == 0:
        continue

    print(f"\n  [{r['card_id']}]")
    print(f"    Template: {r['template']}")
    print(f"    Palabras: {r['palabras']}")
    if n_alta:   print(f"    🔴 ALTA:    {n_alta} palabra(s) sin tilde")
    if n_media:  print(f"    🟠 MEDIA:   {n_media} que/como sin acento")
    if n_baja:   print(f"    🟡 BAJA:    {n_baja} problema(s) de espaciado")
    if n_signos: print(f"    ❓ SIGNOS:  {n_signos} pregunta(s) sin ¿")

print("\n" + "=" * 78)
print("RESUMEN GLOBAL")
print("=" * 78)
print(f"  Templates analizados:   {len(templates)}")
print(f"  Tarjetas analizadas:    {total_tarjetas}")
print(f"  Tarjetas con hallazgos: {len(RESULTADOS)}")
print()
print(f"  🔴 ALTA  (tildes clave):        {total_alta}")
print(f"  🟠 MEDIA (que/como/signos):     {total_media + total_signos}")
print(f"  🟡 BAJA  (espaciado/puntuacion): {total_baja}")
print(f"  TOTAL:                          {total_alta + total_media + total_baja + total_signos}")
print()

# ══════════════════════════════════════════════════════════════════
# [6] Detalle de los 10 hallazgos ALTA mas repetidos
# ══════════════════════════════════════════════════════════════════
from collections import Counter

contador_alta = Counter()
for r in RESULTADOS:
    for palabra, correcta, _ in r["alta"]:
        contador_alta[(palabra, correcta)] += 1

print("=" * 78)
print("TOP 15 PALABRAS SIN TILDE (ALTA)")
print("=" * 78)
for (mal, bien), n in contador_alta.most_common(15):
    print(f"  {n:>4}x  {mal:<25} -> {bien}")

# ══════════════════════════════════════════════════════════════════
# [7] Generar reporte markdown
# ══════════════════════════════════════════════════════════════════
L = []
L.append("# Auditoria de tildes y redaccion — Tarjetas contextuales")
L.append("")
L.append(f"**Generado:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")
L.append(f"**Templates:** {len(templates)} · **Tarjetas:** {total_tarjetas}")
L.append("")
L.append("---")
L.append("")
L.append("## 1. Resumen global")
L.append("")
L.append("| Severidad | Total | Descripcion |")
L.append("|---|---|---|")
L.append(f"| 🔴 ALTA | {total_alta} | Palabras clave sin tilde (catálogo, técnica, sesión...) |")
L.append(f"| 🟠 MEDIA | {total_media} | `que` vs `qué`, `como` vs `cómo` en preguntas |")
L.append(f"| ❓ SIGNOS | {total_signos} | Preguntas sin `¿` al inicio |")
L.append(f"| 🟡 BAJA | {total_baja} | Espaciado, `...` vs `…` |")
L.append(f"| **TOTAL** | **{total_alta + total_media + total_baja + total_signos}** | |")
L.append("")
L.append("---")
L.append("")
L.append("## 2. Top 15 palabras sin tilde (ALTA)")
L.append("")
L.append("| Mal | Correcto | Veces |")
L.append("|---|---|---|")
for (mal, bien), n in contador_alta.most_common(15):
    L.append(f"| `{mal}` | `{bien}` | {n} |")
L.append("")
L.append("---")
L.append("")
L.append("## 3. Detalle por tarjeta")
L.append("")
for r in RESULTADOS:
    n_total = len(r["alta"]) + len(r["media"]) + len(r["baja"]) + len(r["signos"])
    if n_total == 0:
        continue
    L.append(f"### `{r['card_id']}`")
    L.append("")
    L.append(f"- **Template:** `{r['template']}`")
    L.append(f"- **Palabras:** {r['palabras']}")
    L.append(f"- **Hallazgos:** {n_total}")
    L.append("")
    if r["alta"]:
        L.append("**🔴 ALTA:**")
        L.append("")
        L.append("| Mal | Correcto | Contexto |")
        L.append("|---|---|---|")
        for mal, bien, ctx in r["alta"][:20]:
            ctx_esc = ctx.replace("|", "\\|")[:60]
            L.append(f"| `{mal}` | `{bien}` | {ctx_esc} |")
        L.append("")
    if r["media"]:
        L.append("**🟠 MEDIA:**")
        L.append("")
        L.append("| Actual | Correcto | Contexto |")
        L.append("|---|---|---|")
        for mal, bien, ctx in r["media"][:10]:
            ctx_esc = ctx.replace("|", "\\|")[:60]
            L.append(f"| `{mal}` | `{bien}` | {ctx_esc} |")
        L.append("")
    if r["signos"]:
        L.append("**❓ SIGNOS:**")
        L.append("")
        for frag, fix in r["signos"][:10]:
            L.append(f"- `{frag}` -> `{fix}`")
        L.append("")
    if r["baja"]:
        L.append("**🟡 BAJA:**")
        L.append("")
        for desc, mal, bien, ctx in r["baja"][:15]:
            L.append(f"- {desc}: `{mal}` -> `{bien}`")
        L.append("")

OUT = Path("docs/AUDIT_TARJETAS_v1.md")
OUT.parent.mkdir(exist_ok=True)
OUT.write_text("\n".join(L), encoding="utf-8")

print()
print(f"[OK] Reporte: {OUT} ({OUT.stat().st_size} bytes, {len(L)} lineas)")
print()
print("=" * 78)
print("PLAN DE REACCION")
print("=" * 78)
print()
print(f"  Fase 1 (ALTA):  {total_alta} correcciones de tildes clave")
print(f"  Fase 2 (MEDIA): {total_media + total_signos} que/como/signos")
print(f"  Fase 3 (BAJA):  {total_baja} espaciado/puntuacion")
print()
print("  Para aplicar Fase 1+2 (script separado):")
print("    E:\\PythonPortable_Django5\\python.exe scripts\\_fix_tarjetas_v1.py")
print()
print("=" * 78)