"""_diag_mis_cursos.py - Diagnostico ortografia/redaccion en /estudiante/cursos/"""
import sys, re
from pathlib import Path

cwd = Path.cwd()
TPL = cwd / "core" / "templates" / "core" / "estudiante" / "mis_cursos.html"
MODELOS = list((cwd / "core").glob("models*.py"))
VIEWS = list((cwd / "core").glob("views_estudiante*.py"))

# Residuales especificos (evitan tocar .modulo. / ?modulo= / {{ l.modulo.id }})
RESIDUALES = [
    ("RUTA-01", "Cada curso esta formado", "Cada curso está formado"),
    ("RUTA-02", "3 o 4 modulos",          "3 o 4 módulos"),
    ("RUTA-03", "cada modulo contiene",   "cada módulo contiene"),
    ("RUTA-04", "Curso → Modulos → Lecciones", "Curso → Módulos → Lecciones"),
    ("RUTA-05", "dice cuantas lecciones", "dice cuántas lecciones"),
    ("RUTA-06", "DURACION",               "DURACIÓN"),
    ("RUTA-07", "(3 modulos) o 180h (4 modulos)", "(3 módulos) o 180h (4 módulos)"),
    ("RUTA-08", "Estimacion, no obligacion.", "Estimación, no obligación."),
    ("RUTA-09", "Introduccion",           "Introducción"),
    ("RUTA-10", "Consolidacion",          "Consolidación"),
    ("RUTA-11", "Especializacion",        "Especialización"),
    ("RUTA-12", "Por donde empezar:",     "Por dónde empezar:"),
    ("RUTA-13", "cursos estan al 0/12",   "cursos están al 0/12"),
    ("RUTA-14", "(Comprension Lectora,",  "(Comprensión Lectora,"),
    # Badge (puede estar en template, modelo o vista)
    ("BADGE-01", ">Basico<", ">Básico<"),
    ("BADGE-01b", "'Basico'", "'Básico'"),
    ("BADGE-01c", '"Basico"', '"Básico"'),
]

print("=" * 78)
print("DIAGNOSTICO: /estudiante/cursos/ (tarjeta RUTA DE APRENDIZAJE)")
print("=" * 78)

if not TPL.exists():
    print(f"[FAIL] No existe {TPL}"); sys.exit(1)

# Leer en bytes y decodificar (preserva CRLF para el fix)
tpl_bytes = TPL.read_bytes()
tpl_txt = tpl_bytes.decode("utf-8")
has_crlf = b"\r\n" in tpl_bytes
print(f"\n[INFO] {TPL.relative_to(cwd)}  ({len(tpl_bytes)} bytes, {'CRLF' if has_crlf else 'LF'})")

modelos_txt = {p: p.read_text(encoding="utf-8", errors="replace") for p in MODELOS}
views_txt = {p: p.read_text(encoding="utf-8", errors="replace") for p in VIEWS}

print(f"\n[1] Buscando residuales en template + modelos + vistas\n")
print(f"  {'ID':<10} {'DONDE':<10} {'V':>3}  DESCRIPCION")
print(f"  {'-'*10} {'-'*10} {'-'*3}  {'-'*40}")

pendientes = []
for rid, viejo, nuevo in RESIDUALES:
    n_tpl = tpl_txt.count(viejo)
    n_mod = sum(t.count(viejo) for t in modelos_txt.values())
    n_view = sum(t.count(viejo) for t in views_txt.values())

    if n_tpl:
        print(f"  {rid:<10} {'TEMPLATE':<10} {n_tpl:>3}  '{viejo[:40]}'")
        pendientes.append((rid, viejo, nuevo, "template"))
    elif n_mod:
        files = [p.name for p, t in modelos_txt.items() if viejo in t]
        print(f"  {rid:<10} {'MODELO':<10} {n_mod:>3}  '{viejo[:40]}'  [{','.join(files)}]")
        pendientes.append((rid, viejo, nuevo, "modelo"))
    elif n_view:
        files = [p.name for p, t in views_txt.items() if viejo in t]
        print(f"  {rid:<10} {'VISTA':<10} {n_view:>3}  '{viejo[:40]}'  [{','.join(files)}]")
        pendientes.append((rid, viejo, nuevo, "vista"))

if not pendientes:
    print("  (ningun residual encontrado)")

print(f"\n  Total pendientes: {len(pendientes)}")
print(f"     en template: {sum(1 for *_, d in pendientes if d=='template')}")
print(f"     en modelo:   {sum(1 for *_, d in pendientes if d=='modelo')}")
print(f"     en vista:    {sum(1 for *_, d in pendientes if d=='vista')}")

# Render check
print(f"\n[2] Render de /estudiante/cursos/\n")
try:
    import os
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
    sys.path.insert(0, ".")
    import django; django.setup()
    from django.test import Client
    from django.contrib.auth import get_user_model
    U = get_user_model()
    u, _ = U.objects.get_or_create(username="diag_cursos", defaults={"is_active": True})
    u.set_password("T1234!"); u.save()
    try:
        c = Client(); c.login(username="diag_cursos", password="T1234!")
        r = c.get("/estudiante/cursos/")
        print(f"  status: {r.status_code}")
        if r.status_code == 200:
            html = r.content.decode("utf-8", errors="replace")
            checks = {
                "está formado":                "está formado" in html,
                "3 o 4 módulos":               "3 o 4 módulos" in html,
                "cada módulo contiene":        __import__("re").search(r"cada m[oó]dulo\s+contiene", html) is not None,
                "Curso -> Modulos":            "Curso &rarr; Módulos &rarr; Lecciones" in html,
                "cuántas lecciones":           "cuántas lecciones has terminado" in html,
                "Duracion (sin tilde) NO":     "Duracion" not in html,
                "(3 módulos) o 180h (4 módulos)": "(3 módulos) o <strong>180h</strong> (4 módulos)" in html,
                "Estimación, no obligación.":  "Estimación, no obligación." in html,
                "Introducción":                "Introducción" in html,
                "Consolidación":               "Consolidación" in html,
                "Especialización":             "Especialización" in html,
                "Por dónde empezar:":          "Por dónde empezar:" in html,
                "están al 0/12":               "están al <strong>0/12</strong>" in html,
                "(Comprensión Lectora,":       "(Comprensión Lectora," in html,
                "Basico/basico NO (badge)":    "Basico" not in html and "basico" not in html,
                "Básico (badge)":              "Básico" in html,
            }
            fails = 0
            for k, v in checks.items():
                print(f"  [{'OK' if v else 'FAIL'}] {k}")
                if not v: fails += 1
            print(f"\n  Fallos render: {fails}")
    finally:
        u.delete()
except Exception as e:
    print(f"  [SKIP] Django: {e}")