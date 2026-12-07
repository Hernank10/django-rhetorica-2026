"""_fix_audit_vars.py - 10 variables Django con tildes + 1 choice faltante

Detecta bucles {% for X in Y %} para ajustar la variable del bucle si tiene tilde.
Solo aplica si el reemplazo es seguro.
"""
import sys, re
from pathlib import Path

APPLY = "--apply" in sys.argv
cwd = Path.cwd()

# =====================================================================
# PARTE 1: Mostrar bucles actuales (contexto, no modifica)
# =====================================================================
print("=" * 78)
print("PARTE 1: Detección de bucles en templates afectados")
print("=" * 78)

TEMPLATES_AFECTADOS = [
    "core/templates/core/dashboard_estudiante.html",
    "core/templates/core/tecnicas.html",
    "core/templates/core/estudiante/mis_evaluaciones.html",
    "core/templates/core/estudiante/dashboard.html",
]

for rel in TEMPLATES_AFECTADOS:
    p = cwd / rel
    if not p.exists():
        print(f"\n  [SKIP] {rel} no existe")
        continue
    txt = p.read_bytes().decode("utf-8")
    bucles = re.findall(r'{%\s*for\s+(\w+)\s+in\s+(\w+)\s*%}', txt)
    print(f"\n  {p.name}:")
    if bucles:
        for var, iterable in bucles[:8]:
            tiene_tilde = bool(re.search(r'[áéíóúñ]', var))
            mark = "⚠️ CON TILDE" if tiene_tilde else "✓ sin tilde"
            print(f"    {{% for {var} in {iterable} %}}  {mark}")
    else:
        print("    (sin bucles {% for %})")

# =====================================================================
# PARTE 2: Fix del modelo (añadir 'maestria')
# =====================================================================
print("\n" + "=" * 78)
print("PARTE 2: Fix TecnicaGramatical.NIVELES (añadir 'maestria')")
print("=" * 78)

MODELO = cwd / "core/models_gramatica.py"
raw_m = MODELO.read_bytes()
txt_m = raw_m.decode("utf-8")

if "'maestria'" in txt_m or '"maestria"' in txt_m:
    print(f"  [SKIP] 'maestria' ya existe en el modelo")
    aplicado_modelo = False
else:
    nuevo_m = txt_m.replace(
        '("avanzado", "Avanzado"),',
        '("avanzado", "Avanzado"),\n        ("maestria", "Maestría"),'
    )
    if nuevo_m != txt_m:
        aplicado_modelo = True
        if APPLY:
            MODELO.write_bytes(nuevo_m.encode("utf-8"))
            print(f"  [APPLY] 'maestria' añadido a NIVELES")
        else:
            print(f"  [DRY-RUN] Se añadirá: (\"maestria\", \"Maestría\")")
    else:
        aplicado_modelo = False
        print(f"  [WARN] No se encontró la línea ('avanzado', 'Avanzado')")

# =====================================================================
# PARTE 3: Fix de variables con tilde en templates
# =====================================================================
print("\n" + "=" * 78)
print("PARTE 3: Fix variables con tilde en templates")
print("=" * 78)

# (relpath, [(tipo, viejo, nuevo, descripcion)])
# tipo 'regex' usa re.sub; 'literal' usa str.replace
FIXES = {
    "core/templates/core/dashboard_estudiante.html": [
        ("regex", r'{%\s*for\s+técnica\s+in\s+(\w+)\s*%}',
                  r'{% for tecnica in \1 %}',
                  "bucle: técnica → tecnica"),
        ("literal", "{{ técnica.categoria|", "{{ tecnica.categoria|",
                    "técnica.categoria → tecnica.categoria"),
        ("literal", "{{ técnica.nombre|", "{{ tecnica.nombre|",
                    "técnica.nombre → tecnica.nombre"),
        ("literal", "{{ técnicas|length|", "{{ tecnicas|length|",
                    "técnicas|length → tecnicas|length"),
    ],
    "core/templates/core/tecnicas.html": [
        ("regex", r'{%\s*for\s+técnica\s+in\s+(\w+)\s*%}',
                  r'{% for tecnica in \1 %}',
                  "bucle: técnica → tecnica"),
        ("literal", "{{ técnicas|length|", "{{ tecnicas|length|",
                    "técnicas|length → tecnicas|length"),
        ("literal", "{{ técnica.nombre|", "{{ tecnica.nombre|",
                    "técnica.nombre → tecnica.nombre"),
        ("literal", "{{ técnica.descripcion|", "{{ tecnica.descripcion|",
                    "técnica.descripcion → tecnica.descripcion"),
        ("literal", "{{ técnica.categoria|", "{{ tecnica.categoria|",
                    "técnica.categoria → tecnica.categoria"),
    ],
    "core/templates/core/estudiante/mis_evaluaciones.html": [
        ("literal", "{{ c.último|date:", "{{ c.ultimo|date:",
                    "c.último → c.ultimo"),
    ],
    "core/templates/core/estudiante/dashboard.html": [
        ("literal", "{{ cert.certificación.nombre|", "{{ cert.certificacion.nombre|",
                    "cert.certificación.nombre → cert.certificacion.nombre"),
        ("literal", "{{ cert.certificación.get_nivel_display }}",
                    "{{ cert.certificacion.get_nivel_display }}",
                    "cert.certificación.get_nivel_display → cert.certificacion.get_nivel_display"),
    ],
}

total_aplicados = 0
for rel, fixes in FIXES.items():
    p = cwd / rel
    if not p.exists():
        print(f"\n  [SKIP] {rel}")
        continue
    raw = p.read_bytes()
    txt = raw.decode("utf-8")
    has_crlf = b"\r\n" in raw
    print(f"\n  {p.name}  ({len(raw)} bytes, {'CRLF' if has_crlf else 'LF'})")

    cambios = 0
    for tipo, viejo, nuevo, desc in fixes:
        if tipo == "regex":
            matches = list(re.finditer(viejo, txt))
            if matches:
                for m in matches[:1]:
                    print(f"    [OK] {len(matches)}x {desc}")
                    print(f"         match: {m.group(0)!r}")
                txt = re.sub(viejo, nuevo, txt)
                cambios += len(matches)
            else:
                print(f"    [--] 0x  {desc}")
        else:
            n = txt.count(viejo)
            if n:
                txt = txt.replace(viejo, nuevo)
                print(f"    [OK] {n}x  {desc}")
                cambios += n
            else:
                print(f"    [--] 0x  {desc}")

    if cambios > 0 and APPLY:
        p.write_bytes(txt.encode("utf-8"))
        print(f"    [APPLY] {cambios} cambios")
    total_aplicados += cambios

# =====================================================================
print("\n" + "=" * 78)
if not APPLY:
    print(f"[DRY-RUN] {total_aplicados} cambios de template + modelo. Usa --apply.")
else:
    print(f"[APPLY] {total_aplicados} cambios de template aplicados.")
    if aplicado_modelo:
        print("       Modelo modificado. Ejecuta 'manage.py makemigrations core && migrate'.")
print("=" * 78)