"""_fix_panel_dashboard_v2.py - Fix final de 3 residuales partidos por tags HTML"""
import sys
from pathlib import Path

APPLY = "--apply" in sys.argv
TPL = Path("core/templates/core/estudiante/dashboard.html")

if not TPL.exists():
    print(f"[FAIL] No existe {TPL}"); sys.exit(1)

# Sanity check: archivo debe ser UTF-8 válido
raw = TPL.read_bytes()
try:
    txt = raw.decode("utf-8")
    print("[OK] Archivo es UTF-8 valido")
except UnicodeDecodeError as e:
    print(f"[FAIL] No es UTF-8: {e}"); sys.exit(1)

if "Aquí ves" not in txt:
    print("[WARN] No encuentro 'Aquí ves' — posible problema de codificacion")

RESIDUALES = [
    ("RED-01",
     "Esta es tu <strong>central de progreso</strong>",
     "Este es tu <strong>centro de progreso</strong>"),
    ("RED-06",
     "Ya tienes <strong>1 certificado</strong>",
     "Ya tienes <strong>un certificado</strong>"),
    ("ESP-11",
     "Veras las <em>evaluaciones disponibles</em> aparecer aquí",
     "Verás aquí las <em>evaluaciones disponibles</em>"),
]

print("=" * 78)
print(f"FIX dashboard.html v2 (3 residuales con tags)  [{'APPLY' if APPLY else 'DRY-RUN'}]")
print("=" * 78)

aplicados = 0
for rid, viejo, nuevo in RESIDUALES:
    n = txt.count(viejo)
    if n:
        txt = txt.replace(viejo, nuevo)
        print(f"  [{rid}] {n} ocurrencia(s)  OK")
        aplicados += n
    else:
        print(f"  [{rid}] 0 ocurrencias — revisar string exacto")

print()
if aplicados == 0:
    print("[WARN] Nada aplicado")
elif not APPLY:
    print(f"[DRY-RUN] {aplicados} cambios se aplicarian. Usa --apply.")
else:
    TPL.write_text(txt, encoding="utf-8")
    print(f"[APPLY] {aplicados} cambios aplicados en {TPL}")