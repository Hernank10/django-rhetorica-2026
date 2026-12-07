"""_fix_mis_logros_view.py - Filtra solo MCER en la vista mis_logros"""
import sys
from pathlib import Path

APPLY = "--apply" in sys.argv
VIEW = Path("core/views_estudiante.py")

if not VIEW.exists():
    print(f"[FAIL] No existe {VIEW}"); sys.exit(1)

raw = VIEW.read_bytes()
txt = raw.decode("utf-8")
has_crlf = b"\r\n" in raw
print(f"[INFO] {VIEW}  ({len(raw)} bytes, {'CRLF' if has_crlf else 'LF'})")

# Añadir import Q si no existe (arriba del archivo, con los demas imports)
if "from django.db.models import Q" not in txt:
    # Buscar la primera linea 'from django' o 'from core' para insertar antes
    import re
    m = re.search(r'^(from django|from \.\.|from core)', txt, re.MULTILINE)
    if m:
        txt = txt[:m.start()] + "from django.db.models import Q\n" + txt[m.start():]
        print("  [IMPORT] Añadido 'from django.db.models import Q'")
    else:
        print("  [WARN] No se encontro punto de insercion para import Q")

# Reemplazar la linea de por_obtener
viejo_por_obtener = "    por_obtener = Logro.objects.exclude(id__in=obtenidos_ids).order_by("
nuevo_por_obtener = (
    "    # Filtrar solo los 6 logros MCER (ids 31-36, no hay campo diferenciador)\n"
    "    MCER_FILTER = Q(nombre__icontains=\"MCER\") | Q(nombre__regex=r\"^(B1|B2|C1|C2) alcanzado$\")\n"
    "    logros_mcer = Logro.objects.filter(MCER_FILTER)\n"
    "    obtenidos = LogroObtenido.objects.filter(user=u, logro__in=logros_mcer).select_related(\"logro\").order_by(\"logro__puntos_requeridos\")\n"
    "    por_obtener = logros_mcer.exclude(id__in=obtenidos_ids).order_by("
)

if viejo_por_obtener in txt:
    txt = txt.replace(viejo_por_obtener, nuevo_por_obtener)
    print("  [FIX-01] Reemplazado 'por_obtener = Logro.objects.exclude(...)'")
else:
    print("  [WARN] No matcheo la linea 'por_obtener = Logro.objects.exclude(...)'")
    # Mostrar contexto
    import re
    for m in re.finditer(r'.{0,100}por_obtener.{0,150}', txt):
        print(f"  contexto: {m.group(0)!r}")

# Reemplazar total_logros
viejo_total = '        "total_logros": Logro.objects.count(),'
nuevo_total = '        "total_logros": logros_mcer.count(),'
if viejo_total in txt:
    txt = txt.replace(viejo_total, nuevo_total)
    print("  [FIX-02] Reemplazado '\"total_logros\": Logro.objects.count()'")
else:
    print("  [WARN] No matcheo 'total_logros': Logro.objects.count()")

if APPLY and txt != raw.decode("utf-8"):
    VIEW.write_bytes(txt.encode("utf-8"))
    print(f"[APPLY] Guardado. {VIEW.stat().st_size} bytes")
    if has_crlf and b"\r\n" in txt.encode("utf-8"):
        print("[OK] CRLF preservado")
else:
    print(f"[DRY-RUN] Sin escribir. Usa --apply.")