"""_fix_texto_plano.py - Fix 15 tildes reales en texto visible

Solo reemplaza si el hit esta en contexto VISIBLE (fuera de {{ }}, {% %},
<script>, <style>, <!-- -->, atributos HTML). Evita tocar variables/JS.
"""
import sys, re
from pathlib import Path

APPLY = "--apply" in sys.argv
cwd = Path.cwd()
TEMPLATES_BASE = cwd / "core" / "templates"

FIXES = {
    "mi_progreso.html": [
        ("comprension", "comprensión"),
        ("precision", "precisión"),
    ],
    "indice.html": [
        ("progresion", "progresión"),
        ("argumentacion", "argumentación"),
        ("comprension", "comprensión"),
        ("automaticamente", "automáticamente"),
    ],
    "asistida.html": [
        ("categoria", "categoría"),
        ("analisis", "análisis"),
    ],
    "certificaciones_lista.html": [
        ("modulo", "módulo"),
        ("automaticamente", "automáticamente"),
    ],
    "texto_detalle.html": [
        ("revision", "revisión"),
    ],
    "historial.html": [
        ("evaluacion", "evaluación"),
    ],
}

def es_visible(txt, start, end):
    """Verifica si el hit es texto visible (no en {{ }}/{% %}/atributo/JS/CSS/comentario)"""
    pre = txt[:start]
    # 1. Template
    for opener, closer in [("{{", "}}"), ("{%", "%}")]:
        if pre.rfind(opener) > pre.rfind(closer):
            return False
    # 2. Script/Style
    if pre.rfind("<script", 0, start) > pre.rfind("</script>", 0, start):
        return False
    if pre.rfind("<style", 0, start) > pre.rfind("</style>", 0, start):
        return False
    # 3. Comentario HTML
    if pre.rfind("<!--") > pre.rfind("-->"):
        return False
    # 4. Atributo
    wa = txt[max(0, start - 200):start]
    wd = txt[end:end + 200]
    if re.search(r'=\s*["\'][^"\']*$', wa) and re.search(r'^[^"\']*["\']', wd):
        return False
    # 5. Dentro de tag
    if pre.rfind("<") > pre.rfind(">"):
        return False
    return True

print("=" * 78)
print(f"FIX texto plano  [{'APPLY' if APPLY else 'DRY-RUN'}]")
print("=" * 78)

total = 0
for fname, fixes in FIXES.items():
    encontrados = [p for p in TEMPLATES_BASE.rglob(fname) if not any(
        x in str(p) for x in ["backups", "audit_dumps"]
    )]
    if not encontrados:
        print(f"\n  [SKIP] {fname} no encontrado")
        continue

    for p in encontrados:
        raw = p.read_bytes()
        txt = raw.decode("utf-8")
        has_crlf = b"\r\n" in raw
        print(f"\n  {p.relative_to(cwd)}  ({len(raw)} bytes, {'CRLF' if has_crlf else 'LF'})")

        cambios = 0
        for viejo, nuevo in fixes:
            def replace_visible(m):
                if es_visible(txt, m.start(), m.end()):
                    return nuevo
                return m.group(0)

            nuevo_txt = re.sub(re.escape(viejo), replace_visible, txt)
            n_aplicados = nuevo_txt.count(nuevo) - txt.count(nuevo)

            if n_aplicados > 0:
                txt = nuevo_txt
                n_total = len(re.findall(re.escape(viejo), txt)) + n_aplicados
                print(f"    [OK] {n_aplicados}x  {viejo} -> {nuevo}")
                cambios += n_aplicados
            else:
                print(f"    [--] 0x  {viejo} -> {nuevo}")

        if cambios > 0 and APPLY:
            p.write_bytes(txt.encode("utf-8"))
            print(f"    [APPLY] {cambios} cambios")
        total += cambios

print("\n" + "=" * 78)
if not APPLY:
    print(f"[DRY-RUN] {total} cambios. Usa --apply.")
else:
    print(f"[APPLY] {total} cambios aplicados.")