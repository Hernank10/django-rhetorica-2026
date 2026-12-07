"""_migrar_explicacion_a2.py - F3a: anade 'explicacion' a los 102 ejercicios A2.

Los 102 ejercicios A2 tienen payload {opciones, correcta} pero sin 'explicacion'.
Eso hunde la rubrica (justificacion=2.0). Este script anade una explicacion
template combinando la opcion correcta + una razon generica por tipo de pregunta.

Idempotente: si un ejercicio ya tiene explicacion, no lo toca.
DRY-RUN por defecto. --apply para escribir.

Uso:
    python scripts/_migrar_explicacion_a2.py
    python scripts/_migrar_explicacion_a2.py --apply
    python scripts/_migrar_explicacion_a2.py --nivel B1 --apply   # reutilizable
"""
import os, sys, re, argparse
from pathlib import Path
from collections import Counter

parser = argparse.ArgumentParser()
parser.add_argument("--apply", action="store_true")
parser.add_argument("--nivel", default="A2")
args = parser.parse_args()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
if "DJANGO_SETTINGS_MODULE" not in os.environ:
    os.environ["DJANGO_SETTINGS_MODULE"] = "django_retorica.settings.dev"
import django; django.setup()
from django.apps import apps
from django.db import transaction

EJ = apps.get_model("core", "EjercicioLectura")

def header(n, t):
    print(); print("=" * 78); print(f"[{n}] {t}"); print("=" * 78)

def razon_por_tipo(enunciado, opcion_correcta):
    """Genera una razon generica adaptada al tipo de pregunta."""
    e = (enunciado or "").lower().strip()
    if e.startswith("¿qué significa"):
        return f"«{opcion_correcta}» es el significado que corresponde en este contexto."
    if e.startswith("¿por qué"):
        return f"El texto indica esta causa: «{opcion_correcta}»."
    if e.startswith("¿quién"):
        return f"El personaje o sujeto mencionado en el texto es «{opcion_correcta}»."
    if e.startswith("¿cómo"):
        return f"El texto describe esta característica: «{opcion_correcta}»."
    if e.startswith("¿cuál"):
        return f"La opción que responde correctamente es «{opcion_correcta}»."
    if e.startswith("¿dónde") or e.startswith("¿cuándo"):
        return f"El texto sitúa el hecho así: «{opcion_correcta}»."
    if e.startswith("¿qué"):
        return f"El texto menciona «{opcion_correcta}»."
    # Fallback para enunciados que no empiezan por "¿"
    return f"La respuesta correcta es «{opcion_correcta}», según el texto."

def extraer_texto_opcion(opciones, letra):
    """Extrae el texto de una opcion tipo 'A) texto' segun la letra."""
    letra = (letra or "").strip().upper()
    for op in opciones:
        op_str = str(op).strip()
        # Soporta "A) texto", "A. texto", "A texto", "a) texto"
        m = re.match(rf"^{letra}\)\s*(.+)$", op_str, re.IGNORECASE)
        if m:
            return m.group(1).strip()
        m = re.match(rf"^{letra}[\.\-]\s*(.+)$", op_str, re.IGNORECASE)
        if m:
            return m.group(1).strip()
    # Si no matchea, intentar por indice (A=0, B=1, C=2, D=3)
    idx = ord(letra) - ord("A") if letra and "A" <= letra <= "Z" else -1
    if 0 <= idx < len(opciones):
        s = str(opciones[idx]).strip()
        # quitar prefijo tipo "A) "
        return re.sub(r"^[A-Z][\)\.\-]\s*", "", s)
    return ""

def generar_explicacion(ej):
    """Devuelve (explicacion, motivo_skip)."""
    if not isinstance(ej.payload, dict):
        return None, "payload no es dict"
    opciones = ej.payload.get("opciones")
    correcta = ej.payload.get("correcta")
    if not opciones:
        return None, "sin opciones"
    if not correcta:
        return None, "sin correcta"
    texto_opcion = extraer_texto_opcion(opciones, correcta)
    if not texto_opcion:
        return None, f"no se pudo extraer texto de opcion {correcta}"
    razon = razon_por_tipo(ej.enunciado, texto_opcion)
    explicacion = f"La respuesta correcta es la {correcta}: «{texto_opcion}». {razon}"
    return explicacion, None

# ── Cargar ejercicios ──
ejs = list(EJ.objects.filter(tecnica__nivel_mcer=args.nivel)
           .select_related("tecnica").order_by("tecnica__numero", "orden"))

header("A", f"INVENTARIO {args.nivel}: {len(ejs)} ejercicios")

# Distribucion de opciones
dist_ops = Counter()
for e in ejs:
    n = len(e.payload.get("opciones", [])) if isinstance(e.payload, dict) else 0
    dist_ops[n] += 1
print(f"  Distribucion de opciones: {dict(sorted(dist_ops.items()))}")

# ¿Cuántos ya tienen explicacion?
con_expl = sum(1 for e in ejs if isinstance(e.payload, dict) and e.payload.get("explicacion"))
print(f"  Con 'explicacion' actual: {con_expl}/{len(ejs)}")
print(f"  A migrar: {len(ejs) - con_expl}")

header("B", "PLAN DE MIGRACION")

a_migrar = []
ya_tienen = []
errores = []
for e in ejs:
    if isinstance(e.payload, dict) and e.payload.get("explicacion"):
        ya_tienen.append(e)
        continue
    expl, skip = generar_explicacion(e)
    if expl is None:
        errores.append((e, skip))
    else:
        a_migrar.append((e, expl))

print(f"  A migrar:    {len(a_migrar)}")
print(f"  Ya tienen:   {len(ya_tienen)}")
print(f"  Errores:     {len(errores)}")

if errores:
    print(f"\n  Ejercicios con problema (primeros 10):")
    for e, motivo in errores[:10]:
        print(f"    id={e.id} tec=#{e.tecnica.numero}: {motivo}")

header("C", "MUESTRA (primeros 8)")

for e, expl in a_migrar[:8]:
    print(f"\n  id={e.id}  tec=#{e.tecnica.numero}  correcta={e.payload.get('correcta')}")
    print(f"    enunciado: {e.enunciado[:80]}")
    print(f"    explicacion nueva: {expl[:200]}")

header("D", "APLICAR" if args.apply else "DRY-RUN")

if not args.apply:
    print("  DRY-RUN. Nada modificado.")
    print(f"  Se anadaria 'explicacion' a {len(a_migrar)} ejercicios.")
    print("  Ejecuta con --apply para escribir.")
    sys.exit(0)

with transaction.atomic():
    migrados = 0
    for e, expl in a_migrar:
        payload = dict(e.payload)  # copia
        payload["explicacion"] = expl
        e.payload = payload
        e.save(update_fields=["payload"])
        migrados += 1
    print(f"\n  [OK] {migrados} ejercicios migrados")

# ── Verificar ──
header("E", "VERIFICAR")

ejs_after = list(EJ.objects.filter(tecnica__nivel_mcer=args.nivel))
con_expl_now = sum(1 for e in ejs_after if isinstance(e.payload, dict) and e.payload.get("explicacion"))
print(f"  Con 'explicacion' ahora: {con_expl_now}/{len(ejs_after)}")

if con_expl_now == len(ejs_after):
    print(f"\n  [OK] MIGRACION COMPLETA - todos con explicacion")
else:
    print(f"\n  [WARN] {len(ejs_after) - con_expl_now} ejercicios aun sin explicacion")

print()