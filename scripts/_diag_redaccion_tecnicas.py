"""_diag_redaccion_tecnicas.py - Ortografia /redaccion/tecnicas/"""
import sys, re
from pathlib import Path

cwd = Path.cwd()

# Buscar el template
candidatos = [
    cwd / "core" / "templates" / "core" / "redaccion" / "tecnicas.html",
    cwd / "core" / "templates" / "core" / "redaccion" / "catalogo.html",
    cwd / "core" / "templates" / "core" / "redaccion" / "lista.html",
    cwd / "core" / "templates" / "core" / "tecnicas" / "redaccion.html",
]
TPL = None
for p in candidatos:
    if p.exists():
        TPL = p
        break

if not TPL:
    print("[INFO] No existe el template en rutas conocidas. Buscando...")
    for p in (cwd / "core" / "templates").rglob("*redaccion*"):
        print(f"  {p.relative_to(cwd)}")
    for p in (cwd / "core" / "templates").rglob("*tecnicas*"):
        if "redaccion" in str(p).lower() or "tecnica" in p.name.lower():
            print(f"  {p.relative_to(cwd)}")
    sys.exit(1)

raw = TPL.read_bytes()
txt = raw.decode("utf-8")
print(f"[INFO] {TPL.relative_to(cwd)}  ({len(raw)} bytes, {'CRLF' if b'\\r\\n' in raw else 'LF'})")

RESIDUALES = [
    ("RED-01", "estructura sintactica",             "estructura sintáctica"),
    ("RED-02a","una oracion, un parrafo",           "una oración, un párrafo"),
    ("RED-03", "El catálogo esta organizado",       "El catálogo está organizado"),
    ("RED-04", "Por tipo de construccion",          "Por tipo de construcción"),
    ("RED-05", "PARRAFOS (TÉCNICAS 13-120)",        "PÁRRAFOS (TÉCNICAS 13-120)"),
    ("RED-06", "parrafos cortos",                   "párrafos cortos"),
    ("RED-07", "subordinacion avanzada",            "subordinación avanzada"),
    ("RED-08", "exposicion especializada",          "exposición especializada"),
    ("RED-09", "COMO USAR EL CATÁLOGO",             "CÓMO USAR EL CATÁLOGO"),
    ("RED-10", "solo parrafos argumentativos",      "solo párrafos argumentativos"),
    ("RED-11", "si estas empezando",                "si estás empezando"),
    ("RED-12", "menos a mas complejas",             "menos a más complejas"),
    ("RED-13", "dentro de su categoria",            "dentro de su categoría"),
    ("RED-14", "Alterna teoria y práctica",         "Alterna teoría y práctica"),
    ("RED-15", "luego práctica en el taller",       "luego practica en el taller"),
    ("RED-16", "Una oracion es una unidad",         "Una oración es una unidad"),
    ("RED-17", "Un parrafo es una unidad",          "Un párrafo es una unidad"),
    ("RED-18", "donde se evaluan morfosintacticamente", "donde se evalúan morfosintácticamente"),
]

print(f"\n[1] Residuales en template\n")
print(f"  {'ID':<10} {'V':>3}  DESCRIPCION")
print(f"  {'-'*10} {'-'*3}  {'-'*50}")
total = 0
for rid, viejo, nuevo in RESIDUALES:
    n = txt.count(viejo)
    if n:
        print(f"  {rid:<10} {n:>3}  '{viejo[:55]}'")
        total += n
    else:
        frag = viejo.split()[0] if ' ' in viejo else viejo[:15]
        for m in re.finditer(r'.{0,30}' + re.escape(frag) + r'.{0,80}', txt, re.DOTALL):
            ctx = m.group(0).replace('\r', '\\r').replace('\n', '\\n')[:150]
            print(f"  {rid:<10}   0  '{viejo[:55]}'  [contexto: {ctx!r}]")
            break
        else:
            print(f"  {rid:<10}   0  '{viejo[:55]}'  [NO ENCONTRADO]")

print(f"\n  Total: {total}")

# [2] Buscar el modelo
print(f"\n[2] Modelo TecnicaRedaccion u equivalente\n")
try:
    import os
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
    sys.path.insert(0, ".")
    import django; django.setup()
    from django.apps import apps
    Modelo = None
    for nombre in ["TecnicaRedaccion", "TecnicaRedaccionCatalogo", "RedaccionTecnica", "Tecnica"]:
        try:
            Modelo = apps.get_model("core", nombre)
            if Modelo:
                print(f"  Modelo: core.{nombre}")
                break
        except LookupError:
            continue

    if Modelo:
        print(f"  Total: {Modelo.objects.count()}")
        print(f"\n  Campos:")
        for f in Modelo._meta.fields:
            print(f"    {f.name}: {f.__class__.__name__}")

        # Buscar los que tienen 'Oracion' / 'Parrafo' / 'objecion' / 'definicion'
        if hasattr(Modelo, "titulo"):
            print(f"\n  Con 'Oracion' en titulo: {Modelo.objects.filter(titulo__contains='Oracion').count()}")
            print(f"  Con 'Parrafo' en titulo: {Modelo.objects.filter(titulo__contains='Parrafo').count()}")
            for t in Modelo.objects.filter(titulo__contains='Oracion')[:3]:
                print(f"    id={t.id}  titulo={t.titulo!r}")
        if hasattr(Modelo, "nombre"):
            print(f"\n  Con 'Oracion' en nombre: {Modelo.objects.filter(nombre__contains='Oracion').count()}")
            for t in Modelo.objects.filter(nombre__contains='Oracion')[:3]:
                print(f"    id={t.id}  nombre={t.nombre!r}")
    else:
        print("  [WARN] No se encontro modelo. Buscar manualmente:")
        print("    grep -r 'class.*Tecnica' core/models*.py")
except Exception as e:
    print(f"  [SKIP] {e}")

# [3] Vista
print(f"\n[3] Vista: buscar 'redaccion' / 'tecnicas' en views\n")
vistas = list(cwd.glob("core/views*.py"))
for v in vistas:
    content = v.read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(r'def\s+(\w*(?:tecnica|redaccion)\w*)\s*\(', content):
        line_no = content[:m.start()].count('\n') + 1
        print(f"  {v.name}:{line_no}  def {m.group(1)}")