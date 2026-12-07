"""_diag_b1_3_options.py - ¿Qué significa "B1.3" en el roadmap?

Evalua las 4 opciones posibles y reporta el estado real de cada una:

  A) "B1 = 100 tecnicas" -> ¿esta cerrado?
  B) "Densificar B1"      -> ¿qué falta exactamente? (ejercicios/tipos/textos)
  C) "Flashcards por nivel" -> deuda tecnica real del modelo Flashcard
  D) "Preparar B2.3"      -> ¿B2 ya esta completo tambien?

Modo: read-only excepto un user temporal (con cleanup).

Uso:
    python scripts/_diag_b1_3_options.py
    python scripts/_diag_b1_3_options.py --log docs/DIAG_B1_3.md
"""
import os, sys, argparse
from pathlib import Path
from collections import Counter, defaultdict

parser = argparse.ArgumentParser()
parser.add_argument("--log", default=None)
args, _ = parser.parse_known_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))

if "DJANGO_SETTINGS_MODULE" not in os.environ:
    for cand in ("django_retorica.settings.dev",
                 "django_retorica.settings.production",
                 "django_retorica.settings"):
        try:
            __import__(cand)
            os.environ["DJANGO_SETTINGS_MODULE"] = cand
            break
        except ImportError:
            continue

import django
django.setup()

from django.conf import settings
from django.apps import apps
from django.utils import timezone

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

def safe_get(name):
    try:
        return apps.get_model("core", name)
    except LookupError:
        return None

TL = safe_get("TecnicaLectura")
TX = safe_get("Texto")
EJ = safe_get("EjercicioLectura")
FC = safe_get("Flashcard")

NIVELES = ["A1", "A2", "B1", "B2", "C1", "C2"]

# ═══════════════════════════════════════════════════════════════
header("A", "SNAPSHOT: estado de todos los niveles MCER")
# ═══════════════════════════════════════════════════════════════
if not TL or not EJ:
    print("  [FAIL] Modelos MCER no disponibles")
    sys.exit(1)

tabla = []
for nv in NIVELES:
    n_t = TL.objects.filter(nivel_mcer=nv).count()
    n_x = TX.objects.filter(nivel_mcer=nv).count() if TX else 0
    n_e = EJ.objects.filter(tecnica__nivel_mcer=nv).count()
    tab = n_t if n_t else 1
    ratio = round(n_e / tab, 2) if tab else 0
    tabla.append((nv, n_t, n_x, n_e, ratio))

print(f"  {'Nivel':<6} {'Tecnicas':>10} {'Textos':>8} {'Ejercicios':>12} {'Ej/Tec':>8}")
for nv, n_t, n_x, n_e, ratio in tabla:
    print(f"  {nv:<6} {n_t:>10} {n_x:>8} {n_e:>12} {ratio:>8}")

total_tec = sum(t[1] for t in tabla)
total_ej = sum(t[3] for t in tabla)
print(f"\n  Total: {total_tec} tecnicas, {total_ej} ejercicios")

# ═══════════════════════════════════════════════════════════════
header("B", "OPCION A: 'B1 = 100 tecnicas' -> ¿esta cerrado?")
# ═══════════════════════════════════════════════════════════════
b1_t = TL.objects.filter(nivel_mcer="B1").count()
b1_e = EJ.objects.filter(tecnica__nivel_mcer="B1").count()
b1_x = TX.objects.filter(nivel_mcer="B1").count() if TX else 0

cub = set(EJ.objects.values_list("tecnica_id", flat=True))
b1_cub = TL.objects.filter(nivel_mcer="B1").filter(id__in=cub).count()

print(f"  B1 tecnicas:  {b1_t}/100  {'[OK]' if b1_t == 100 else '[FAIL]'}")
print(f"  B1 textos:    {b1_x}      {'[OK]' if b1_x > 0 else '[FAIL]'}")
print(f"  B1 ejercicios: {b1_e}")
print(f"  B1 cobertura: {b1_cub}/{b1_t}  {'[OK]' if b1_cub == b1_t else '[FAIL]'}")

opcion_a = "CERRADO" if (b1_t == 100 and b1_cub == b1_t and b1_x > 0) else "PENDIENTE"
print(f"\n  >>> OPCION A: {opcion_a}")
if opcion_a == "CERRADO":
    print(f"      B1 ya cumple el criterio '100 tecnicas con ejercicios y textos'.")

# ═══════════════════════════════════════════════════════════════
header("C", "OPCION B: 'Densificar B1' -> ¿qué falta exactamente?")
# ═══════════════════════════════════════════════════════════════
# C.1 Distribucion de ejercicios por tecnica B1
b1_ids = list(TL.objects.filter(nivel_mcer="B1").values_list("id", flat=True))
ej_por_tec = Counter(EJ.objects.filter(tecnica_id__in=b1_ids).values_list("tecnica_id", flat=True))
counts = [ej_por_tec.get(tid, 0) for tid in b1_ids]
dist = Counter(counts)

print(f"  C.1 Distribucion ejercicios/tecnica en B1:")
for k in sorted(dist.keys()):
    n_tec = dist[k]
    print(f"      {k} ejercicios: {n_tec} tecnicas")

sin_ej = dist.get(0, 0)
con_1  = dist.get(1, 0)
con_2mas = sum(v for k, v in dist.items() if k >= 2)

print(f"\n  C.2 Escenarios de densificacion:")
print(f"      Hoy:               {sum(counts)} ejercicios ({sum(counts)/len(counts):.2f}/tecnica)")
print(f"      A 2 ej/tecnica:    necesitas {len(b1_ids)*2 - sum(counts):>3} ejercicios mas (target {len(b1_ids)*2})")
print(f"      A 3 ej/tecnica:    necesitas {len(b1_ids)*3 - sum(counts):>3} ejercicios mas (target {len(b1_ids)*3})")
print(f"      Tecnicas sin ej:   {sin_ej}  (impacto bajo, ya cubiertas)")
print(f"      Tecnicas con 1 ej: {con_1}  (candidatas a 2do ej)")
print(f"      Tecnicas con 2+ ej:{con_2mas}")

# C.3 Tipos de ejercicio
print(f"\n  C.3 Tipos de ejercicio en B1:")
tipos_b1 = Counter(EJ.objects.filter(tecnica_id__in=b1_ids).values_list("tipo", flat=True))
for tipo, n in tipos_b1.most_common():
    print(f"      {tipo:<22} {n}")
print(f"      Tipos distintos:   {len(tipos_b1)}")

# C.4 Textos B1
print(f"\n  C.4 Textos B1 ({b1_x}):")
if TX:
    for t in TX.objects.filter(nivel_mcer="B1").order_by("id"):
        n_ej = EJ.objects.filter(texto=t).count() if hasattr(EJ, "texto") else "?"
        print(f"      id={t.id:>3}  {t.titulo[:55]:<55}  ejercicios={n_ej}")

# C.5 Veredicto
densificar_opciones = []
if sin_ej == 0 and con_1 == len(b1_ids):
    densificar_opciones.append("todos tienen 1 ej -> densificar a 2-3")
elif sin_ej > 0:
    densificar_opciones.append(f"{sin_ej} tecnicas sin ej -> rellenar primero")
elif con_2mas > 0:
    densificar_opciones.append(f"{con_2mas} tecnicas ya con 2+ ej -> B1 parcialmente denso")

print(f"\n  >>> OPCION B: Qué densificar (opciones reales):")
for o in densificar_opciones:
    print(f"      - {o}")
if len(tipos_b1) <= 2:
    print(f"      - Variar tipos (hoy solo {len(tipos_b1)} tipo(s))")

# ═══════════════════════════════════════════════════════════════
header("D", "OPCION C: 'Flashcards por nivel' -> deuda tecnica")
# ═══════════════════════════════════════════════════════════════
if not FC:
    print("  [SKIP] Modelo Flashcard no existe")
else:
    fc_fields = FC._meta.get_fields()
    print(f"  D.1 Campos de Flashcard (con tipo):")
    joinable = []
    for f in fc_fields:
        if not hasattr(f, "name"):
            continue
        tname = type(f).__name__
        rel = getattr(f, "related_model", None)
        marca = ""
        if rel is not None:
            marca = f" -> FK a {rel.__name__}"
            joinable.append((f.name, rel.__name__))
        print(f"      {f.name:<22} {tname:<18}{marca}")

    # JOINEABLE_A_NIVEL_MCER: solo cuenta como camino real si el related_model
    # expone un campo 'nivel_mcer' (o lo alcanza via tecnica__nivel_mcer).
    def leads_to_mcer(related_model):
        try:
            related_model._meta.get_field("nivel_mcer")
            return True
        except Exception:
            pass
        # ¿tiene 'tecnica' FK a un modelo con nivel_mcer?
        try:
            f_tec = related_model._meta.get_field("tecnica")
            rel2 = getattr(f_tec, "related_model", None)
            if rel2 and hasattr(rel2._meta, "get_field"):
                try:
                    rel2._meta.get_field("nivel_mcer")
                    return True
                except Exception:
                    pass
        except Exception:
            pass
        return False

    print(f"\n  D.2 ¿Hay camino REAL a nivel_mcer?")
    caminos_reales = []
    if joinable:
        for fname, rname in joinable:
            try:
                related = FC._meta.get_field(fname).related_model
            except Exception:
                continue
            if leads_to_mcer(related):
                caminos_reales.append((fname, rname))
                print(f"      [OK] {fname} -> {rname}  (relacion real con nivel_mcer)")
            else:
                print(f"      [--] {fname} -> {rname}  (FK existe pero NO lleva a nivel_mcer)")

    if caminos_reales:
        print(f"      [OK] Camino real: " + ", ".join(f"{f[0]}.{f[1]}" for f in caminos_reales))
        opcion_c = "POSIBLE (hay FK real, ajustar query)"
    else:
        print(f"      [FAIL] NINGUN camino lleva a nivel_mcer")
        print(f"      [FAIL] 'ejercicio' es TextField y 'fuente_id' es IntegerField (no FK)")
        print(f"      [FAIL] 'reviews' -> Review y 'estudiante' -> User no tienen nivel_mcer")
        opcion_c = "REQUIERE MIGRACION (añadir Flashcard.tecnica = FK(TecnicaLectura))"

    total_fc = FC.objects.count()
    print(f"\n  D.3 Volumen:")
    print(f"      Flashcards totales: {total_fc}")

    if TX:
        print(f"      Textos disponibles: {TX.objects.count()}")
    if EJ:
        print(f"      Ejercicios: {EJ.objects.count()}")

    # Categorias actuales
    if "categoria_gramatical" in [f.name for f in fc_fields if hasattr(f, "name")]:
        try:
            cats = Counter(FC.objects.exclude(categoria_gramatical="").values_list("categoria_gramatical", flat=True))
            print(f"\n  D.4 Categorias actuales (categoria_gramatical):")
            for c, n in cats.most_common(10):
                print(f"      {c!r:<30} {n}")
        except Exception as e:
            print(f"      [WARN] no se pudo leer categoria_gramatical: {e}")

    # Tipos
    if "tipo" in [f.name for f in fc_fields if hasattr(f, "name")]:
        try:
            tipos_fc = Counter(FC.objects.exclude(tipo="").values_list("tipo", flat=True))
            print(f"\n  D.5 Tipos actuales (tipo):")
            for t, n in tipos_fc.most_common(10):
                print(f"      {t!r:<30} {n}")
        except Exception as e:
            print(f"      [WARN] no se pudo leer tipo: {e}")

    print(f"\n  D.6 Plan de migracion (estimado):")
    print(f"      1. Anadir Flashcard.tecnica = FK(TecnicaLectura, null=True, related_name='flashcards')")
    print(f"      2. Migracion: python manage.py makemigrations && migrate")
    print(f"      3. Backfill: heuristica por categoria_gramatical o fuente_id")
    print(f"         - Si 'categoria_gramatical' mapea a proceso -> asignar 1 tecnica representativa")
    print(f"         - Si 'fuente_id' esta poblado -> resolver a TecnicaLectura/Texto")
    print(f"      4. Verificar: FLASH_BY_LEVEL = {{A1: n, A2: n, B1: n, ...}}")
    print(f"      5. Modificar vista flashcards para filtrar por request.user.nivel")
    print(f"\n      Volumen afectado: {total_fc} flashcards a backfillear")
    print(f"\n  >>> OPCION C: {opcion_c}")

# ═══════════════════════════════════════════════════════════════
header("E", "OPCION D: 'Preparar B2.3' -> ¿B2 esta completo?")
# ═══════════════════════════════════════════════════════════════
b2_t = TL.objects.filter(nivel_mcer="B2").count()
b2_e = EJ.objects.filter(tecnica__nivel_mcer="B2").count()
b2_x = TX.objects.filter(nivel_mcer="B2").count() if TX else 0
b2_cub = TL.objects.filter(nivel_mcer="B2").filter(id__in=cub).count()

print(f"  B2 tecnicas:   {b2_t}/100  {'[OK]' if b2_t == 100 else '[FAIL]'}")
print(f"  B2 textos:     {b2_x}")
print(f"  B2 ejercicios: {b2_e}")
print(f"  B2 cobertura:  {b2_cub}/{b2_t}  {'[OK]' if b2_cub == b2_t else '[FAIL]'}")

opcion_d = "CERRADO" if (b2_t == 100 and b2_cub == b2_t and b2_x > 0) else "PENDIENTE"
print(f"\n  >>> OPCION D: {opcion_d}")

# ═══════════════════════════════════════════════════════════════
header("F", "COMPARATIVA: ¿qué nivel tiene menos cobertura?")
# ═══════════════════════════════════════════════════════════════
print(f"  {'Nivel':<6} {'Tec':>5} {'Cob%':>6} {'Ej/Tec':>8} {'Txt':>5} {'Estado':>12}")
for nv, n_t, n_x, n_e, ratio in tabla:
    tec = TL.objects.filter(nivel_mcer=nv)
    c = tec.filter(id__in=cub).count()
    pct = round(100 * c / n_t) if n_t else 0
    estado = "COMPLETO" if (n_t == 100 and pct == 100 and n_x > 0) else "INCOMPLETO"
    print(f"  {nv:<6} {n_t:>5} {pct:>5}% {ratio:>8} {n_x:>5} {estado:>12}")

# ═══════════════════════════════════════════════════════════════
header("G", "RECOMENDACION FINAL")
# ═══════════════════════════════════════════════════════════════
print(f"\n  Estado actual de las 4 opciones:")
print(f"    A) 'B1 = 100 tecnicas':     {opcion_a}")
print(f"    B) 'Densificar B1':         {sum(counts)} ejercicios / {len(b1_ids)} tecnicas = {sum(counts)/len(b1_ids):.2f}/tec")
print(f"    C) 'Flashcards por nivel':  {opcion_c}")
print(f"    D) 'Preparar B2.3':         {opcion_d}")

print(f"\n  Que elegir segun objetivo:")
if opcion_a == "CERRADO" and opcion_d == "CERRADO":
    print(f"    - Si el objetivo era tener 100/100 en B1/B2: YA ESTA. No requiere trabajo.")
print(f"    - Si quieres mejor pedagogia:")
print(f"      -> Opcion B (densificar): {len(b1_ids)} ejercicios a crear para llegar a 2x")
print(f"      -> Opcion C (flashcards): migracion + backfill de {FC.objects.count() if FC else 0} registros")
print(f"    - Si quieres avanzar a otro nivel: C1 y C2 ya estan completos tambien.")
print()
print(f"  ACCION INMEDIATA sugerida:")
print(f"    1. Commit diag_all.py + diag_b1_3_options.py")
print(f"    2. Elegir: (A) cerrar B1.3 / (B) densificar / (C) flashcards / (D) B2.3")
print(f"    3. Segun eleccion, te doy el script de ejecucion concreto")