"""_fix_panel_dashboard_v3.py - Re-aplica los 23 fixes preservando CRLF/LF original"""
import sys
from pathlib import Path

APPLY = "--apply" in sys.argv
TPL = Path("core/templates/core/estudiante/dashboard.html")

# Leer bytes y decodificar SIN newline translation
raw_bytes = TPL.read_bytes()
txt = raw_bytes.decode("utf-8")

# Detectar line ending original (para el reporte)
has_crlf = b"\r\n" in raw_bytes
print(f"[INFO] Line endings originales: {'CRLF' if has_crlf else 'LF'}")

# Los 20 fixes de v1 + los 3 fixes con tags de v2, todos juntos
RESIDUALES = [
    # v1 (20)
    ("Modulo", "Módulo"),
    ("tiene modulos", "tiene módulos"),
    ("termines un modulo", "termines un módulo"),
    ("Como leer tus", "Cómo leer tus"),
    ("que estas inscrito", "que estás inscrito"),
    ("Si estas empezando", "Si estás empezando"),
    ("Inscribete", "Inscríbete"),
    ("Comprension", "Comprensión"),
    ("lo demas", "lo demás"),
    ("es una guia", "es una guía"),
    ("Revisalo", "Revísalo"),
    ("conseguir mas", "conseguir más"),
    ("Suma a tu progreso", "Suman a tu progreso"),
    ("Aprobarlas desbloquea", "Aprobarla desbloquea"),
    ("los logros desbloqueados", "tus logros desbloqueados"),
    ("Descargables en PDF", "Se pueden descargar en PDF"),
    ("Sube con práctica", "Sube con la práctica"),
    ("10 min/día basta", "Con 10 minutos al día basta"),
    ("te sube en el ranking", "te hace subir en el ranking"),
    ("B2...", "B2…"),
    # v2 (3, con tags)
    ("Esta es tu <strong>central de progreso</strong>",
     "Este es tu <strong>centro de progreso</strong>"),
    ("Ya tienes <strong>1 certificado</strong>",
     "Ya tienes <strong>un certificado</strong>"),
    ("Veras las <em>evaluaciones disponibles</em> aparecer aquí",
     "Verás aquí las <em>evaluaciones disponibles</em>"),
    # opcional: extra
    ("Aun no has obtenido", "Aún no has obtenido"),
]

print(f"FIX dashboard.html v3  [{'APPLY' if APPLY else 'DRY-RUN'}]")
print("=" * 78)

aplicados = 0
for viejo, nuevo in RESIDUALES:
    n = txt.count(viejo)
    if n:
        txt = txt.replace(viejo, nuevo)
        print(f"  [OK] {n}x  '{viejo[:45]}'")
        aplicados += n
    else:
        print(f"  [--] 0x   '{viejo[:45]}'")

print()
if aplicados == 0:
    print("[WARN] Nada aplicado")
elif not APPLY:
    print(f"[DRY-RUN] {aplicados} cambios. Usa --apply.")
else:
    # Escribir bytes preservando exactamente lo que quedo en txt
    TPL.write_bytes(txt.encode("utf-8"))
    print(f"[APPLY] {aplicados} cambios. File size: {TPL.stat().st_size} bytes")