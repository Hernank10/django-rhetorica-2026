"""_diag_mis_logros.py - Diagnostico ortografia + datos /estudiante/logros/"""
import sys, re
from pathlib import Path

cwd = Path.cwd()
TPL = cwd / "core" / "templates" / "core" / "estudiante" / "mis_logros.html"

RESIDUALES = [
    ("LOG-01", "tu posicion en el ranking",  "tu posición en el ranking"),
    ("LOG-02a", "Cuantos mas logros",         "Cuántos más logros"),
    ("LOG-02b", "mas arriba estaras",         "más arriba estarás"),
    ("LOG-03", "Posicion global",             "Posición global"),
    ("LOG-04a", "Como ganar puntos",          "Cómo ganar puntos"),
    ("LOG-04b", "mas rápido",                 "más rápido"),
    ("LOG-05", "repasandolas",                "repasándolas"),
    ("LOG-06", "automaticamente",             "automáticamente"),
    ("LOG-07", "clasificacion",               "clasificación"),
]

print("=" * 78)
print("DIAGNOSTICO: /estudiante/logros/")
print("=" * 78)

if not TPL.exists():
    print(f"[FAIL] No existe {TPL}"); sys.exit(1)

raw = TPL.read_bytes()
txt = raw.decode("utf-8")
print(f"\n[INFO] {TPL.relative_to(cwd)}  ({len(raw)} bytes, {'CRLF' if b'\\r\\n' in raw else 'LF'})")

print(f"\n[1] Residuales ortograficos en template\n")
print(f"  {'ID':<10} {'V':>3}  DESCRIPCION")
print(f"  {'-'*10} {'-'*3}  {'-'*40}")
total_ort = 0
for rid, viejo, nuevo in RESIDUALES:
    n = txt.count(viejo)
    print(f"  {rid:<10} {n:>3}  '{viejo[:50]}'")
    total_ort += n

# Subtitulo 'hasta 900 pts'
print(f"\n[2] Subtitulo del total de puntos\n")
for pat in ["hasta 900 pts", "hasta 1500 pts", "hasta 100 pts", "900 pts", "1500 pts"]:
    n = txt.count(pat)
    if n: print(f"  '{pat}': {n}x")

# Tabla hardcoded vs DB: buscar valores clave en el template
print(f"\n[3] Tabla hardcoded en template (buscar pts)\n")
for m in re.finditer(r'(\d+)\s*(?:pts|puntos)', txt):
    print(f"  valor: {m.group(1)} en contexto: ...{txt[max(0,m.start()-40):m.end()+5]!r}...")

# Consultar DB
print(f"\n[4] Logros reales en DB\n")
try:
    import os
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
    sys.path.insert(0, ".")
    import django; django.setup()
    from django.apps import apps
    # Intentar varios nombres de modelo
    Logro = None
    for nombre in ["Logro", "Logros", "Achievement", "LogroUsuario"]:
        if apps.is_installed("core"):
            try:
                Logro = apps.get_model("core", nombre)
                if Logro: 
                    print(f"  Modelo encontrado: core.{nombre}")
                    break
            except LookupError:
                continue
    if Logro:
        qs = Logro.objects.all()[:20]
        print(f"  Total: {Logro.objects.count()}")
        for obj in qs:
            campos = {}
            for f in obj._meta.fields:
                if f.name in ("id", "nombre", "titulo", "descripcion", "puntos", "requisito", "nivel", "emoji", "icono"):
                    campos[f.name] = getattr(obj, f.name, "?")
            print(f"    {campos}")
    else:
        print("  [WARN] No se encontro modelo de logros. Buscar manualmente:")
        print("    grep -r 'class Logro\\|class.*Logro' core/models*.py")
except Exception as e:
    print(f"  [SKIP] {e}")

# Render
print(f"\n[5] Render de /estudiante/logros/\n")
try:
    from django.test import Client
    from django.contrib.auth import get_user_model
    U = get_user_model()
    u, _ = U.objects.get_or_create(username="diag_logros", defaults={"is_active": True})
    u.set_password("T1234!"); u.save()
    try:
        c = Client(); c.login(username="diag_logros", password="T1234!")
        r = c.get("/estudiante/logros/")
        print(f"  status: {r.status_code}")
        if r.status_code == 200:
            html = r.content.decode("utf-8", errors="replace")
            checks = {
                "tu posición en el ranking":  "tu posición en el ranking" in html,
                "Cuántos más logros":         "Cuántos más logros" in html,
                "más arriba estarás":         "más arriba estarás" in html,
                "Posición global":            "Posición global" in html,
                "Cómo ganar":                 "Cómo ganar" in html,
                "más rápido":                 "más rápido" in html,
                "repasándolas":               "repasándolas" in html,
                "automáticamente":            "automáticamente" in html,
                "clasificación":              "clasificación" in html,
            }
            fails = 0
            for k, v in checks.items():
                print(f"  [{'OK' if v else 'FAIL'}] {k}")
                if not v: fails += 1
            print(f"\n  Fallos render: {fails}")
    finally:
        u.delete()
except Exception as e:
    print(f"  [SKIP] {e}")