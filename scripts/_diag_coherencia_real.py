import os, sys, re
from pathlib import Path
from collections import defaultdict
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
import django; django.setup()
from django.apps import apps

EJ = apps.get_model("core", "EjercicioLectura")
TX = apps.get_model("core", "Texto")

STOPWORDS = {
    "para","como","porque","cuando","donde","sobre","entre","desde","hasta",
    "segun","texto","oracion","frase","palabra","palabras","siguiente",
    "correcta","incorrecta","verdadera","falsa","dice","menciona","aparece",
    "indica","significa","cual","que","quien","donde","cuando","por",
    "con","los","las","una","uno","del","este","esta","estos","estas",
    "mas","pero","hace","hizo","sido","tiene","tenia","segun","el","la",
}
def tokens(text):
    if not text: return set()
    words = re.findall(r"\b[a-záéíóúñü]+\b", str(text).lower())
    return {w for w in words if len(w) > 4 and w not in STOPWORDS}

def tiene_contenido_en_comun(ej, tx):
    """Verifica si AL MENOS una opción de respuesta tiene tokens en común con el texto."""
    if not ej.payload or not isinstance(ej.payload, dict):
        return False
    ops = ej.payload.get("opciones", [])
    tx_tokens = tokens(tx.cuerpo)
    for op in ops:
        # Limpiar el prefijo "A) "
        op_clean = re.sub(r"^[A-Z]\)\s*", "", str(op))
        if tokens(op_clean) & tx_tokens:
            return True
    return False

niveles = ["A1", "A2", "B1", "B2", "C1", "C2"]
for nivel in niveles:
    textos = {t.id: t for t in TX.objects.filter(nivel_mcer=nivel)}
    if not textos:
        continue
    print(f"\n=== {nivel} ({len(textos)} textos) ===")
    for tx in textos.values():
        ejs = list(EJ.objects.filter(texto=tx).select_related("tecnica"))
        if not ejs:
            print(f"  [VACIO] id={tx.id} {tx.titulo[:40]}")
            continue
        con_contenido = sum(1 for e in ejs if tiene_contenido_en_comun(e, tx))
        pct = 100 * con_contenido / len(ejs)
        estado = "OK " if pct >= 70 else "MAL "
        print(f"  [{estado}] id={tx.id:>3}  {len(ejs):>3} ej  {con_contenido:>3} con contenido ({pct:>5.1f}%)  {tx.titulo[:40]}")