"""_diag_certificados.py - Ortografia + mojibake + 50 vs 5"""
import sys, re
from pathlib import Path

cwd = Path.cwd()
TPL = cwd / "core" / "templates" / "core" / "estudiante" / "mis_certificados.html"

if not TPL.exists():
    print(f"[FAIL] No existe {TPL}"); sys.exit(1)

raw = TPL.read_bytes()
txt = raw.decode("utf-8")
print(f"[INFO] {TPL.relative_to(cwd)}  ({len(raw)} bytes, {'CRLF' if b'\\r\\n' in raw else 'LF'})")

RESIDUALES = [
    ("CERT-01", "solucion de problemas",  "solución de problemas"),
    ("CERT-02", ">Basico<",               ">Básico<"),
    ("CERT-03", "Certificación basico",   "Certificación básico"),
    ("CERT-04", "MÃ³dulo",                 "Módulo"),
]

print(f"\n[1] Residuales en template\n")
print(f"  {'ID':<10} {'V':>3}  DESCRIPCION")
print(f"  {'-'*10} {'-'*3}  {'-'*40}")
for rid, viejo, nuevo in RESIDUALES:
    n = txt.count(viejo)
    print(f"  {rid:<10} {n:>3}  '{viejo[:50]}'")

print(f"\n[2] Como se renderiza el badge de nivel en el template\n")
for m in re.finditer(r'.{0,80}nivel.{0,100}', txt, re.IGNORECASE):
    ctx = m.group(0).replace('\r', '\\r').replace('\n', '\\n')[:200]
    print(f"  {ctx!r}")
    # Primer match suele ser el del badge
    break

print(f"\n[3] Donde se renderiza 'descripcion' del certificado\n")
for m in re.finditer(r'.{0,80}(certificacion|cert)\.(descripcion|nivel|nombre|titulo).{0,100}', txt, re.IGNORECASE):
    ctx = m.group(0).replace('\r', '\\r').replace('\n', '\\n')[:220]
    print(f"  {ctx!r}")

print("\n[4] Bucle {% for %} en el template\n")
for m in re.finditer(r'{%\s*for\s+\w+\s+in\s+[^%]+%}', txt):
    line_no = txt[:m.start()].count('\n') + 1
    print(f"  L{line_no}: {m.group(0)}")

print(f"\n[5] Vista + modelos: buscar 'certificacion' + 'NIVEL'/'choices'\n")
for f in ["core/views_estudiante.py", "core/models.py", "core/models_certificaciones.py"]:
    p = cwd / f
    if not p.exists(): continue
    print(f"\n  --- {f} ---")
    content = p.read_text(encoding="utf-8", errors="replace")
    # Imports y lineas clave
    for m in re.finditer(r'(def\s+\w*certific\w*|class\s+\w*[Cc]ertific\w*|NIVEL\w*\s*=|choices\s*=)', content):
        line_no = content[:m.start()].count('\n') + 1
        # Tomar la linea y la siguiente
        line_end = content.find('\n', m.end())
        line = content[m.start():line_end if line_end > 0 else len(content)]
        print(f"    L{line_no}: {line.strip()[:120]}")

print(f"\n[6] DB: Certificacion (modelo + datos)\n")
try:
    import os
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
    sys.path.insert(0, ".")
    import django; django.setup()
    from django.apps import apps
    Cert = None
    for nombre in ["Certificacion", "Certificado", "Certification"]:
        try:
            Cert = apps.get_model("core", nombre)
            if Cert: 
                print(f"  Modelo: core.{nombre}")
                break
        except LookupError:
            continue
    if Cert:
        print(f"  Total: {Cert.objects.count()}")
        print(f"\n  Campos del modelo:")
        for f in Cert._meta.fields:
            print(f"    {f.name}: {f.__class__.__name__}")
        print(f"\n  Primeros 3 y ultimos 3:")
        for c in list(Cert.objects.all()[:3]) + list(Cert.objects.all().order_by('-id')[:3]):
            data = {}
            for f in c._meta.fields:
                if f.name in ("id", "nombre", "titulo", "descripcion", "nivel"):
                    data[f.name] = getattr(c, f.name, None)
            print(f"    {data}")
        # Verificar mojibake
        print(f"\n  Buscando 'MÃ³dulo' en DB:")
        mojibake_qs = Cert.objects.filter(descripcion__contains="MÃ³dulo")
        print(f"    {mojibake_qs.count()} registros con mojibake 'MÃ³dulo'")
        for c in mojibake_qs:
            print(f"    id={c.id}  descripcion={c.descripcion!r}")
    else:
        print("  [WARN] No se encontro modelo de certificaciones")
except Exception as e:
    print(f"  [SKIP] {e}")