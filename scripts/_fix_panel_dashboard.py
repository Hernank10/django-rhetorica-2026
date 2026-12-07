"""_fix_panel_dashboard.py - Corrige SOLO core/templates/core/estudiante/dashboard.html"""
import sys
from pathlib import Path

APPLY = "--apply" in sys.argv
TPL = Path("core/templates/core/estudiante/dashboard.html")

if not TPL.exists():
    print(f"[FAIL] No existe {TPL}"); sys.exit(1)

RESIDUALES = [
    ("ESP-01", "Modulo", "Módulo"),
    ("ESP-02", "tiene modulos", "tiene módulos"),
    ("ESP-03", "termines un modulo", "termines un módulo"),
    ("ESP-04", "Como leer tus", "Cómo leer tus"),
    ("ESP-05", "que estas inscrito", "que estás inscrito"),
    ("ESP-06", "Si estas empezando", "Si estás empezando"),
    ("ESP-07", "Inscribete", "Inscríbete"),
    ("ESP-08", "Comprension", "Comprensión"),
    ("ESP-09", "lo demas", "lo demás"),
    ("ESP-10", "es una guia", "es una guía"),
    ("ESP-12", "Revisalo", "Revísalo"),
    ("ESP-13", "conseguir mas", "conseguir más"),
    ("CON-01", "Suma a tu progreso", "Suman a tu progreso"),
    ("CON-02", "Aprobarlas desbloquea", "Aprobarla desbloquea"),
    ("CON-03", "los logros desbloqueados", "tus logros desbloqueados"),
    ("RED-02", "Descargables en PDF", "Se pueden descargar en PDF"),
    ("RED-03", "Sube con práctica", "Sube con la práctica"),
    ("RED-04", "10 min/día basta", "Con 10 minutos al día basta"),
    ("RED-05", "te sube en el ranking", "te hace subir en el ranking"),
    ("TIP-01", "B2...", "B2…"),
]

txt = TPL.read_text(encoding="utf-8")
original = txt

print("=" * 78)
print(f"FIX dashboard.html  [{'APPLY' if APPLY else 'DRY-RUN'}]")
print("=" * 78)

aplicados = 0
for rid, viejo, nuevo in RESIDUALES:
    n = txt.count(viejo)
    if n:
        txt = txt.replace(viejo, nuevo)
        print(f"  [{rid}] {n} ocurrencia(s): '{viejo[:40]}' -> '{nuevo[:40]}'")
        aplicados += n
    else:
        print(f"  [{rid}] 0 ocurrencias (no esta en dashboard.html)")

print()
if aplicados == 0:
    print("[WARN] No se aplico nada. Revisa el Paso 1.")
elif not APPLY:
    print(f"[DRY-RUN] {aplicados} cambios se aplicarian. Usa --apply.")
else:
    TPL.write_text(txt, encoding="utf-8")
    print(f"[APPLY] {aplicados} cambios aplicados en {TPL}")