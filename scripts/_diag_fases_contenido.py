"""_diag_fases_contenido.py - Diagnostico de las 5 fases de contenido A1.

Read-only. Por fase muestra:
  A. Estado actual
  B. Gap
  C. Siguiente paso concreto
  D. Plantilla CSV (si aplica)

Uso:
    python scripts/_diag_fases_contenido.py
    python scripts/_diag_fases_contenido.py --export-csvs
"""
import os, sys, re, csv, argparse
from pathlib import Path
from collections import Counter, defaultdict

parser = argparse.ArgumentParser()
parser.add_argument("--export-csvs", action="store_true", help="Exporta plantillas CSV a docs/")
args, _ = parser.parse_known_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
if "DJANGO_SETTINGS_MODULE" not in os.environ:
    os.environ["DJANGO_SETTINGS_MODULE"] = "django_retorica.settings.dev"
import django; django.setup()
from django.apps import apps

TL = apps.get_model("core", "TecnicaLectura")
EJ = apps.get_model("core", "EjercicioLectura")
TX = apps.get_model("core", "Texto")

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

def sub(n, t):
    print(f"\n  --- {n}. {t} ---")

def wc(text):
    if not text: return 0
    text = re.sub(r"<[^>]+>", " ", str(text))
    return len(re.findall(r"\b[\wáéíóúñÁÉÍÓÚÑü]+\b", text))

# ═══════════════════════════════════════════════════════════════
header("F1", "FASE 1 — CURADURIA DE TEXTOS (objetivo: 10-12 textos, 60-100 palabras)")
# ═══════════════════════════════════════════════════════════════

textos = list(TX.objects.filter(nivel_mcer="A1").order_by("id"))

sub("A", "Textos actuales")
print(f"  Total: {len(textos)}")
for t in textos:
    words = wc(t.cuerpo)
    en_rango = "✓" if 60 <= words <= 100 else "✗"
    print(f"  [{en_rango}] id={t.id:>3}  {t.titulo[:40]:<40}  {words:>4} palabras")

sub("B", "Gap")
faltan = max(0, 10 - len(textos))
fuera_rango = sum(1 for t in textos if not (60 <= wc(t.cuerpo) <= 100))
print(f"  Textos a escribir:     {faltan}")
print(f"  Textos a reescribir:   {fuera_rango}  (>100 palabras)")
print(f"  Objetivo:              10-12 textos en rango 60-100")

sub("C", "Siguiente paso")
print(f"""
  1. Reescribir los {fuera_rango} textos actuales a 60-100 palabras
     (recortar sin perder coherencia)
  2. Escribir {faltan} textos nuevos. Temas sugeridos (A1):
       - Presentación personal (nombre, edad, origen, familia)
       - Rutina diaria (hora, actividades, dias de la semana)
       - Descripción de un lugar (habitación, barrio, ciudad)
       - Instrucciones simples (cómo hacer X: receta, manual)
       - Opinión básica (me gusta / no me gusta + razón simple)
       - Diálogo corto (2 personajes, 4-6 líneas)
""")

sub("D", "Ficha por texto (para reescribir)")

if args.export_csvs:
    path = ROOT / "docs" / "plantilla_textos_a1.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id_actual", "titulo_actual", "palabras_actuales",
                    "titulo_nuevo", "cuerpo_nuevo", "palabras_objetivo",
                    "nivel", "tema"])
        for t in textos:
            w.writerow([t.id, t.titulo, wc(t.cuerpo),
                        t.titulo, "", "60-100", "A1", ""])
        # filas vacías para los 6 nuevos
        for i in range(1, max(1, 10 - len(textos)) + 1):
            w.writerow(["", "", "", f"Nuevo texto {i}", "", "60-100", "A1", ""])
    print(f"  [OK] Plantilla exportada: {path}")

# ═══════════════════════════════════════════════════════════════
header("F2", "FASE 2 — MAPEO TEXTO↔TÉCNICA (objetivo: max 15 técnicas por texto)")
# ═══════════════════════════════════════════════════════════════

tec_por_texto = defaultdict(set)
texto_por_tec = defaultdict(set)
for ej in EJ.objects.filter(tecnica__nivel_mcer="A1").values("tecnica_id", "texto_id"):
    if ej["texto_id"]:
        tec_por_texto[ej["texto_id"]].add(ej["tecnica_id"])
        texto_por_tec[ej["tecnica_id"]].add(ej["texto_id"])

sub("A", "Mapeo actual")
print(f"  {'texto':<40}  {'tecnicas':>8}  {'estado':>12}")
for t in textos:
    n = len(tec_por_texto.get(t.id, set()))
    estado = "OK" if n <= 15 else f"SOBRECARGA ({n})"
    print(f"  id={t.id:>3} {t.titulo[:35]:<35}  {n:>8}  {estado:>12}")

sin_texto = [tid for tid in TL.objects.filter(nivel_mcer="A1").values_list("id", flat=True)
             if tid not in texto_por_tec]
print(f"\n  Tecnicas sin texto:   {len(sin_texto)}")

sub("B", "Gap")
sobrecargados = sum(1 for tid, tecs in tec_por_texto.items() if len(tecs) > 15)
print(f"  Textos sobrecargados: {sobrecargados} (>15 tecnicas)")
print(f"  Tecnicas sin texto:   {len(sin_texto)}")
print(f"  Textos disponibles:   {len(textos)}  (objetivo 10-12)")
print(f"  Tecnicas por texto:   ~{len(TL.objects.filter(nivel_mcer='A1'))/max(1,len(textos)):.1f}  (objetivo max 15)")

sub("C", "Siguiente paso")
print(f"""
  1. Con 10-12 textos, la distribucion natural es 8-10 tecnicas por texto
     (100 tecnicas / 10 textos = 10 tecnicas/texto)
  2. Reasignar tecnicas: cada tecnica debe estar asociada al texto que
     mejor la soporte semanticamente
  3. Priorizar tecnicas por proceso:
       P1 (Localizar)   - funcionan con cualquier texto
       P2 (Inferir)     - necesitan texto con emociones/implícitos
       P3 (Reconocer)   - necesitan texto con estructura clara
       P4 (Distinguir)  - necesitan texto con pares opuestos

  Regla: si un texto soporta 20+ tecnicas, partirlo en dos textos
  o reasignar el exceso a otros textos.
""")

if args.export_csvs:
    path = ROOT / "docs" / "plantilla_mapeo_tecnicas_textos.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tecnica_id", "tecnica_numero", "tecnica_proceso",
                    "tecnica_titulo", "texto_actual_id", "texto_sugerido_id"])
        for t in TL.objects.filter(nivel_mcer="A1").order_by("numero"):
            actual = list(texto_por_tec.get(t.id, set()))
            w.writerow([t.id, t.numero, t.proceso, t.titulo[:60],
                        actual[0] if actual else "", ""])
    print(f"  [OK] Plantilla exportada: {path}")

# ═══════════════════════════════════════════════════════════════
header("F3", "FASE 3 — REEMPLAZAR 98 PLACEHOLDERS CON CONTENIDO REAL")
# ═══════════════════════════════════════════════════════════════

PLACEHOLDER_PATTERNS = [
    r"\(repaso\)",
    r"^¿A qué técnica corresponde",
    r"corresponde esta descripción",
]

def es_placeholder(enunciado):
    if not enunciado: return False
    for p in PLACEHOLDER_PATTERNS:
        if re.search(p, enunciado, re.IGNORECASE):
            return True
    return False

placeholders = []
reales = 0
for ej in EJ.objects.filter(tecnica__nivel_mcer="A1").select_related("tecnica"):
    if es_placeholder(ej.enunciado):
        placeholders.append(ej)
    else:
        reales += 1

sub("A", "Estado actual")
print(f"  Ejercicios reales:   {reales}")
print(f"  Placeholders:        {len(placeholders)}")
print(f"  Total:               {reales + len(placeholders)}")

por_proceso = Counter(ej.tecnica.proceso for ej in placeholders)
print(f"\n  Placeholders por proceso:")
for proc in ("P1", "P2", "P3", "P4"):
    print(f"    {proc}: {por_proceso.get(proc, 0)}")

sub("B", "Gap")
print(f"  A reescribir:        {len(placeholders)}")
print(f"  Deben ser:           multiple_choice con texto real de contexto")
print(f"  Formato del payload: {{'opciones': [...], 'correcta': 'A|B|C', 'explicacion': '...'}}")

sub("C", "Ejemplo de reescritura (tecnica P1 'Localizar lugar')")
print("""
  PLACEHOLDER ACTUAL:
    enunciado: "¿A qué técnica corresponde esta descripción: 'Localizar
               el lugar donde ocurre un hecho'? (repaso)"
    opciones:  [A) ..., B) Localizar el lugar..., C) ...]
    correcta:  B

  CONTENIDO REAL:
    texto:     "Ayer Lucía llevó a su perro Toby al parque del barrio.
               Mientras jugaban, Toby se alejó persiguiendo una paloma..."
    enunciado: "¿Dónde estaba Toby cuando lo encontraron?"
    opciones:  [A) En el parque del barrio,
                B) Cerca de la fuente,
                C) En casa de un vecino]
    correcta:  B
    explicacion: "El texto dice 'cerca de la fuente'. El parque es el lugar
                  general, no el punto exacto."
""")

sub("D", "Placeholders pendientes (primeros 15)")

if args.export_csvs:
    path = ROOT / "docs" / "plantilla_98_placeholders.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ejercicio_id", "tecnica_id", "tecnica_numero",
                    "tecnica_proceso", "tecnica_titulo", "texto_id",
                    "enunciado_actual", "enunciado_nuevo",
                    "opcion_a", "opcion_b", "opcion_c",
                    "correcta", "explicacion"])
        for ej in placeholders:
            w.writerow([ej.id, ej.tecnica.id, ej.tecnica.numero,
                        ej.tecnica.proceso, ej.tecnica.titulo[:60],
                        ej.texto_id or "",
                        ej.enunciado[:80],
                        "", "", "", "", "", ""])
    print(f"  [OK] Plantilla exportada: {path}")

for ej in placeholders[:15]:
    print(f"  #{ej.tecnica.numero:>3}  [{ej.tecnica.proceso}]  {ej.enunciado[:60]}")

if len(placeholders) > 15:
    print(f"  ... y {len(placeholders) - 15} más")

# ═══════════════════════════════════════════════════════════════
header("F4", "FASE 4 — VALIDACION POR PARES + PILOTO CON ESTUDIANTES")
# ═══════════════════════════════════════════════════════════════

sub("A", "Ejercicios reales que necesitan validacion")
# Reutilizar logica simplificada de rubrica
def score_a1_align(tx_id):
    tx = TX.objects.filter(id=tx_id).first() if tx_id else None
    if not tx: return 1
    w = wc(tx.cuerpo)
    if 60 <= w <= 100: return 5
    if 40 <= w < 60 or 100 < w <= 130: return 3
    return 2

def score_clarity(enunciado):
    if not enunciado: return 1
    largo = len(enunciado)
    verbs = {"localizar","inferir","reconocer","distingue","identificar",
             "localiza","infiere","reconoce","distingue","identifica",
             "buscar","encontrar","deducir","diferenciar","clasificar"}
    if any(v in enunciado.lower() for v in verbs) and 30 <= largo <= 250:
        return 5
    if largo < 20: return 2
    return 3

def score_distractors(payload):
    if not isinstance(payload, dict) or "opciones" not in payload: return 1
    opciones = payload.get("opciones", [])
    if len(opciones) != 3: return 2
    largos = [len(o) for o in opciones]
    diff = max(largos) - min(largos)
    if diff <= 20: return 5
    if diff <= 40: return 4
    return 2

def score_justification(payload):
    if not isinstance(payload, dict): return 1
    return 5 if payload.get("explicacion") else 2

ejercicios_real = list(EJ.objects.filter(tecnica__nivel_mcer="A1").select_related("tecnica"))
ejercicios_real = [e for e in ejercicios_real if not es_placeholder(e.enunciado)]

scores = defaultdict(list)
for ej in ejercicios_real:
    scores["A1_align"].append(score_a1_align(ej.texto_id))
    scores["claridad"].append(score_clarity(ej.enunciado))
    scores["distractores"].append(score_distractors(ej.payload))
    scores["justificacion"].append(score_justification(ej.payload))

print(f"  Ejercicios reales: {len(ejercicios_real)}")
print(f"\n  Score promedio por criterio (rúbrica 1-5):")
for k in ("A1_align", "claridad", "distractores", "justificacion"):
    prom = sum(scores[k]) / len(scores[k]) if scores[k] else 0
    print(f"    {k:<15} {prom:.2f}/5")

prom_global = sum(sum(scores[k]) for k in scores) / (len(scores) * len(ejercicios_real))
print(f"\n  Promedio global: {prom_global:.2f}/5  (objetivo >= 4.0)")

sub("B", "Ejercicios con score bajo (a revisar manualmente)")
bajos = []
for ej in ejercicios_real:
    s = (score_a1_align(ej.texto_id) + score_clarity(ej.enunciado) +
         score_distractors(ej.payload) + score_justification(ej.payload)) / 4
    if s < 3.5:
        bajos.append((ej, s))
print(f"  Total: {len(bajos)} de {len(ejercicios_real)}")
for ej, s in bajos[:10]:
    print(f"  #{ej.tecnica.numero:>3}  score={s:.1f}  {ej.enunciado[:60]}")
if len(bajos) > 10:
    print(f"  ... y {len(bajos) - 10} más")

sub("C", "Siguiente paso")
print(f"""
  1. Revisar los {len(bajos)} ejercicios con score < 3.5
     - Falla principal: A1_align (texto demasiado largo) + claridad
  2. Validacion con estudiantes (5-10):
     - Tasa de acierto esperada: 60-75%
     - Si >90%: demasiado faciles
     - Si <40%: mal formulados
  3. Re-escribir los que fallen validacion
  4. Objetivo: rúbrica >= 4.0/5 antes de Fase 5
""")

# ═══════════════════════════════════════════════════════════════
header("F5", "FASE 5 — SEED Y VERIFICACION FINAL")
# ═══════════════════════════════════════════════════════════════

sub("A", "Estado actual del seed")
pilot = ROOT / "scripts" / "pilot_test.py"
if pilot.exists():
    txt = pilot.read_text(encoding="utf-8", errors="replace")
    checks = {
        "[11] WARNINGS":         "header(11," in txt,
        "[12] DASHBOARD":        "header(12," in txt,
        "[13] DENSIFICACION_A1": "header(13," in txt,
    }
    for k, ok in checks.items():
        print(f"  {k:<25} {'[OK]' if ok else '[MISS]'}")
else:
    print("  [MISS] pilot_test.py no existe")

csv_full = ROOT / "docs" / "plan_densificacion_A1_full.csv"
print(f"  CSV maestro:  {'[OK] existe' if csv_full.exists() else '[MISS] no existe'}")

sub("B", "Comandos del seed (ya escritos)")
print("""
  Cuando tengas el CSV lleno:
    1. Borrar placeholders:
       E.objects.filter(enunciado__contains="(repaso)").delete()
    2. Re-sembrar con contenido real:
       python scripts/_seed_densificacion_a1.py --mode csv --apply
    3. Verificar:
       python scripts/_diag_contenido_a1.py
       # Ratio 2.00, Rubrica >= 4.0, Placeholders 0
    4. Pilot:
       python scripts/pilot_test.py
       # Debe seguir 13/13 OK
""")

# ═══════════════════════════════════════════════════════════════
header("PLAN", "RESUMEN EJECUTIVO — 5 FASES")
# ═══════════════════════════════════════════════════════════════

print(f"""
  ┌─────────────────────────────────────────────────────────────────┐
  │ FASE │ ESTADO ACTUAL              │ GAP           │ SIGUIENTE    │
  ├─────────────────────────────────────────────────────────────────┤
  │  1   │ {len(textos):>2} textos, {sum(1 for t in textos if not (60 <= wc(t.cuerpo) <= 100))} fuera de rango      │ +{faltan} textos    │ Escribir y   │
  │      │                             │               │ reescribir   │
  ├─────────────────────────────────────────────────────────────────┤
  │  2   │ ~{len(TL.objects.filter(nivel_mcer='A1'))/max(1,len(textos)):.0f} tec/texto ({sobrecargados} textos >15)  │ max 15/tex    │ Reasignar    │
  │      │                             │               │ tecnicas     │
  ├─────────────────────────────────────────────────────────────────┤
  │  3   │ {len(placeholders)} placeholders ({reales} reales)     │ 0 placeholder │ Rellenar CSV │
  ├─────────────────────────────────────────────────────────────────┤
  │  4   │ Rubrica {prom_global:.2f}/5, {len(bajos)} ejercicios < 3.5 │ Rubrica >=4.0 │ Validacion   │
  ├─────────────────────────────────────────────────────────────────┤
  │  5   │ Seed workflow listo         │ Pilot [13] OK │ Ejecutar     │
  └─────────────────────────────────────────────────────────────────┘

  Proximo paso CONCRETO (hoy):
    Opcion A) Escribir 1 texto nuevo de prueba (60-100 palabras)
              para calibrar tono y nivel
    Opcion B) Empezar Fase 3 (placeholders) - mas concreta y medible
    Opcion C) Revisar los {len(bajos)} ejercicios con score bajo
""")

print()
print("  Para exportar plantillas CSV: python scripts/_diag_fases_contenido.py --export-csvs")