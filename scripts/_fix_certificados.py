"""_fix_certificados.py - NIVEL_CHOICES + template + filtro vista (bytes-safe)"""
import sys
from pathlib import Path

APPLY = "--apply" in sys.argv
cwd = Path.cwd()

FIXES = {
    "core/models.py": [
        ("MODEL-01",
         "        ('bronce', 'Bronce'),",
         "        ('basico', 'Básico'),\n        ('intermedio', 'Intermedio'),\n        ('avanzado', 'Avanzado'),\n        ('experto', 'Experto'),\n        ('bronce', 'Bronce'),"),
    ],
    "core/templates/core/estudiante/mis_certificados.html": [
        ("CERT-01", "solucion de problemas", "solución de problemas"),
        ("CERT-05", "{{ c.certificacion.nivel|capfirst }}", "{{ c.certificacion.get_nivel_display }}"),
    ],
    "core/views_estudiante.py": [
        ("VIEW-01",
         "    disponibles = Certificacion.objects.filter(activa=True).exclude(\n        id__in=obtenidos_ids\n    )",
         "    disponibles = Certificacion.objects.filter(activa=True).exclude(\n        nombre__regex=r'^Certificación [0-9]+$'\n    ).exclude(\n        id__in=obtenidos_ids\n    )"),
    ],
}

print(f"FIX certificados  [{'APPLY' if APPLY else 'DRY-RUN'}]")
print("=" * 78)

total = 0
for relpath, fixes in FIXES.items():
    p = cwd / relpath
    if not p.exists():
        print(f"\n[WARN] No existe {relpath}"); continue
    raw = p.read_bytes()
    txt = raw.decode("utf-8")
    has_crlf = b"\r\n" in raw
    print(f"\n{relpath}  ({len(raw)} bytes, {'CRLF' if has_crlf else 'LF'})")
    cambios = 0
    for rid, viejo, nuevo in fixes:
        n = txt.count(viejo)
        if n:
            txt = txt.replace(viejo, nuevo)
            print(f"  [{rid}] {n}x  '{viejo[:50].strip()}'")
            cambios += n
        else:
            print(f"  [{rid}] 0x  '{viejo[:50].strip()}'")
    if cambios and APPLY:
        p.write_bytes(txt.encode("utf-8"))
        print(f"  [APPLY] {cambios} cambios ({'CRLF' if has_crlf else 'LF'} preservado)")
    total += cambios

print()
if total == 0:
    print("[WARN] Nada aplicado")
elif not APPLY:
    print(f"[DRY-RUN] {total} cambios. Usa --apply.")
else:
    print(f"[APPLY] {total} cambios aplicados")