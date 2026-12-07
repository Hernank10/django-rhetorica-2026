"""_verify_texto_plano.py (v2) - Solo verifica los archivos realmente modificados"""
import sys
from pathlib import Path

cwd = Path.cwd()

# Solo estos archivos fueron modificados (confirmados por git status)
ARCHIVOS_ESPERADOS = {
    "core/templates/core/certificaciones_lista.html": ["módulo", "automáticamente"],
    "core/templates/core/lectura/asistida.html": ["categoría", "análisis"],
    "core/templates/core/lectura/indice.html": ["progresión", "argumentación", "comprensión", "automáticamente"],
    "core/templates/core/lectura/mi_progreso.html": ["comprensión", "precisión"],
    "core/templates/core/lectura/texto_detalle.html": ["revisión"],
    "core/templates/core/redaccion/historial.html": ["evaluación"],
    "core/templates/core/redaccion/indice.html": ["progresión", "argumentación", "comprensión", "automáticamente"],
}

# Términos que NO deben aparecer en texto visible (versiones viejas)
TERMINOS_VIEJOS = {
    "core/templates/core/certificaciones_lista.html": ["modulo ", "Obten el certificado"],
    "core/templates/core/lectura/asistida.html": ["categoria gramatical", "su analisis"],
    "core/templates/core/lectura/indice.html": ["progresion del", "argumentacion<", "comprension</strong>", "evalua morfosintaxis automaticamente"],
    "core/templates/core/lectura/mi_progreso.html": ["comprension)", "buena                             comprension", "(comprension lectora)", "La comprension mejora", "precision</strong>"],
    "core/templates/core/lectura/texto_detalle.html": ["Pendiente de revision"],
    "core/templates/core/redaccion/historial.html": ["ninguna evaluacion.", "no has realizado"],
}

print("=" * 78)
print("VERIFY: fixes de texto plano (solo archivos modificados)")
print("=" * 78)

fails = 0
for relpath, palabras in ARCHIVOS_ESPERADOS.items():
    p = cwd / relpath
    if not p.exists():
        print(f"\n  [SKIP] {relpath}")
        continue
    txt = p.read_bytes().decode("utf-8")
    print(f"\n  {relpath}")
    for palabra in palabras:
        ok = palabra in txt
        print(f"    [{'OK' if ok else 'FAIL'}] contiene '{palabra}'")
        if not ok: fails += 1
    # Negativos (si estan definidos)
    for viejo in TERMINOS_VIEJOS.get(relpath, []):
        ok = viejo not in txt
        print(f"    [{'OK' if ok else 'FAIL'}] NO contiene '{viejo[:40]}'")
        if not ok: fails += 1

print()
print("RESULTADO:", "COMPLETA" if fails == 0 else f"{fails} FALLOS")