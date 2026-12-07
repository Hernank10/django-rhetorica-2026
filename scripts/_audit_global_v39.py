"""Auditoria global v8->v39: JSON + BD, 27 textos."""
import os, sys, re, json
from pathlib import Path
sys.path.insert(0, ".")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from core.models_lectura import Texto

# Patrones mal acumulados (v8 -> v39)
MAL = [
    # v8-v10 espejos
    r"\ba el\b(?=\s*[.,;:!?])", r"\besta en m[ií]\b", r"\b[Ee]l pasó del\b",
    r"\bes fijó\b", r"\bTe preguntó\b", r"\bTe llamó a\b", r"\ba mi,",
    r"\bno se que\b", r"\baplicó un marco\b", r"\bprimer terminó\b",
    r"\bcada anunció\b", r"\ben cambió\b",
    # v11-v12 mercancia
    r"\bteorico\b", r"\btraves\b", r"\bseras\b", r"\bantitesis\b",
    r"\bhegemonia\b", r"\bterminos\b", r"\bepoca\b", r"\bcientifica\b",
    r"\bcritica la fe\b",
    # v13 cuento
    r"\bcajon\b", r"\bescalofrio\b", r"\bvertigo\b", r"\bCortazar\b",
    r"\bquizá si,\b", r"\bY el, Aurelio\b",
    # v14-v36 discurso institucional
    r'"cambió"', r"\(sinecdoque\)", r"\bhiperboles\b",
    r"describe como se hizo",
    # v15 desinformacion
    r"\bcriticamente\b", r"\bmediatica\b", r"\bhipocresia\b",
    r"\bdicotomia\b", r"\bestadistica\b", r"\bgraficos\b",
    r"\bcapitan\b", r"\bmetodologia\b", r"\bmayoria\b",
    r"\bantiguedad\b", r"\bcalculo\b", r"\blogica\b", r"\bDeberiamos\b",
    # v16 ruido
    r"\bdeberian\b", r"\bdisenadas\b", r"\bfilosofo\b", r"\brepubblica\b",
    # v17 lentitud
    r"\bdiran\b", r"\bobjetaran\b", r"\bextranamente\b", r"\bcafe\b",
    r"\bMilán Kundera\b", r"\bme preguntó:",
    # v18 relojes
    r"\bdon Elias\b", r"\btomabamos\b", r"\bhablabamos\b", r"\bperdia\b",
    r"\bDecidi\b", r"\bcambiaria\b", r"\bcajon\b",
    # v19 moviles
    r"\bobtenian\b", r"\bfracasaran\b", r"\bencontraran trabajó\b",
    r"\bTu defiendes\b", r"\bcada pasó\b",
    # v20-v21 Amina
    r"\bautobus\b", r"\bexodo\b", r"\bcaida\b", r"\bavion\b",
    r"\bsubvencion\b", r"\bevolucion\b", r"\bse moria\b",
    r"\bal pasó del tiempo\b",
    # v23 fuerza
    r"\bdemostro\b", r"\ben como\b", r"\bdemas\b", r"\bempirica\b",
    r"\bpsicologa\b", r"\bsubtitulo\b", r"\bSubtitulos\b", r"\bcataforica\b",
    # v24 turismo
    r"\balcanzo\b", r"\brecord\b", r"\bGotico\b", r"\bhistoricos\b",
    r"\bcaido\b", r"\bdecada\b", r"\bquebrarian\b", r"\baumentaria\b",
    r"\bmediterranea\b", r"\butopia\b", r"\bAmsterdam\b",
    # v25 semana
    r"\bhosteleria\b", r"\bhundira\b", r"\bautomaticamente\b",
    r"\btopico\b", r"\bparafrasis\b", r"\binteres\b",
    # v26 Santiago
    r"\brecien\b", r"\boido\b", r"\bmiro\b", r"\bentendio\b",
    r"\binmovil\b", r"\bvacio\b", r"\bvolvian\b", r"\baparecio\b",
    r"\bVolveria\b", r"\boir\b", r"\brecordaria\b", r"\bclimax\b",
    r"\bsu trabajó\b", r"\bLloro\. Lloro\b", r"\bPor tu si\b",
    # v27 deberes
    r"\bensena\b", r"\breunion\b", r"\bnumericos\b",
    # v28 cuadro
    r"\bguia\b", r"\babri\b", r"\binsistio\b", r"\breviso\b",
    r"\bobservo\b", r"\bladron\b", r"\brompio\b", r"\bconcluyo\b",
    r"\bconfeso\b", r"\bresolvio\b", r"\bsimpatico\b", r"\bcomun\b",
    # v29 gato
    r"\bse sento\b", r"\bpajaros\b", r"\bse estiro\b", r"\bbostezo\b",
    r"\besperandolo\b", r"\btiene frió\b",
    # v30 granja
    r"\bexclamo\b", r"\bmaiz\b", r"\brecogio\b", r"\bcocino\b",
    r"\bcompartio\b", r"\benganan\b", r"\bcomio\b", r"\bganaderia\b",
    r"\bseria\b",
    # v31 escuela
    r"\bfutbol\b", r"\bmediodia\b", r"\bHabra\b", r"\bCerraran\b",
    r"\bpasara\b",
    # v32 fiesta
    r"\bcumplia\b", r"\bsabado\b", r"\bpreparo\b", r"\bsoplo\b",
    r"\bdurmio\b", r"\brefran\b", r"\britmica\b", r"\bcontinua dentro\b",
    # v33 receta
    r"Hoy te enseñó", r"\banadimos\b", r"\bremovio\b", r"\belectrica\b",
    r"\bcontesto\b", r"\bentendio\b", r"\btratara sobre\b",
    # v34 reciclaje
    r"\bComo funciona el reciclaje\b", r"\bplastico\b", r"\bfabricas\b",
    r"\bcreible\b", r"\bmoriran\b", r"Si u anunció dice",
    # v35 redes institutos
    r"\bno evitarse\b",
    # v36-v36b discurso
    r"que tropo aparece", r"que fenómeno discursivo",
    # v37 IA
    r"\bautomatica\b", r"\bpermitiendoles\b", r"\bvinculo\b",
    r"\bacompanamiento\b", r"\bestara\b", r"como integrarla",
    r"\breves\b", r"\bocurrio\b", r"\baprenderan\b", r"\btrabajaran\b",
    r"\banimó\b", r"que es la tecnología", r"\bal cambió\b",
    # v38 manipulación
    r"Revista de Analisis Politico", r"\blinguista\b", r"\besloganes\b",
    r"\bEsta formula\b", r"\bdecadas\b", r"\bsenalando\b",
    r"\bciudadania\b", r"\besta condenado\b",
    # v39 sujeto
    r"\ba si mismas\b", r"inconsciente esta estructurado",
    r"'Tu eres emprendedor'", r"\(Levi-Strauss\)",
    # transversales
    r"\bSeleccion multiple\b", r"¿Cómo esta\b", r"¿Desde que\b",
]

def contenido_de(t):
    c = f"{t.titulo} {(t.cuerpo or '')} {(t.fuente or '')}"
    for ej in t.ejercicios.all():
        c += " " + (ej.enunciado or "")
        if isinstance(ej.payload, dict):
            for o in ej.payload.get("opciones", []):
                c += " " + str(o)
    return c

print("=" * 72)
print("AUDITORIA GLOBAL v8->v39 (JSON + BD)")
print("=" * 72)

# ── BD ──
print("\n[BD]")
problemas_bd = 0
for t in Texto.objects.all().order_by("nivel_mcer", "orden"):
    c = contenido_de(t)
    for pat in MAL:
        m = re.search(pat, c)
        if m:
            print(f"  [WARN] {t.titulo[:45]}: '{m.group(0)}'")
            problemas_bd += 1
if problemas_bd == 0:
    print("  [OK] sin residuos en BD")
else:
    print(f"  Total: {problemas_bd} problemas en BD")

# ── JSON ──
print("\n[JSON]")
data = json.loads(Path("scripts/_lectura_textos_demo.json").read_text(encoding="utf-8"))
problemas_json = 0
for t in data:
    c = f"{t.get('titulo','')} {t.get('cuerpo','')} {t.get('fuente','')}"
    for ej in t.get("ejercicios", []):
        c += " " + (ej.get("enunciado") or "")
        if isinstance(ej.get("payload"), dict):
            for o in ej["payload"].get("opciones", []):
                c += " " + str(o)
    for pat in MAL:
        m = re.search(pat, c)
        if m:
            print(f"  [WARN] {t.get('titulo','')[:45]}: '{m.group(0)}'")
            problemas_json += 1
if problemas_json == 0:
    print("  [OK] sin residuos en JSON")
else:
    print(f"  Total: {problemas_json} problemas en JSON")

print()
print("=" * 72)
if problemas_bd == 0 and problemas_json == 0:
    print("[OK] *** TODO LIMPIO: BD y JSON sin residuos ***")
else:
    print(f"[WARN] BD={problemas_bd} | JSON={problemas_json}")
    print("       Revisa los textos listados antes de commitear.")
    sys.exit(1)