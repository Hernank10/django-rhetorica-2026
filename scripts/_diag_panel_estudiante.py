"""_diag_panel_estudiante.py - Auditoria ortografia/redaccion del panel /estudiante/"""
import sys, os
from pathlib import Path
from datetime import datetime

print("=" * 78)
print("DIAGNOSTICO: ortografia y redaccion del panel /estudiante/")
print("=" * 78)

cwd = Path.cwd()

RESIDUALES = [
    # Tildes - "modulo" (3 formas)
    ("ESP-01", "Modulo",              "Módulo",              "Modulo -> Modulo (encabezado)"),
    ("ESP-02", "tiene modulos",       "tiene módulos",       "modulos -> modulos"),
    ("ESP-03", "termines un modulo",  "termines un módulo",  "modulo -> modulo (singular)"),
    # Otras tildes
    ("ESP-04", "Como leer tus",       "Cómo leer tus",       "Como -> Como"),
    ("ESP-05", "que estas inscrito",  "que estás inscrito",  "estas -> estas (1)"),
    ("ESP-06", "Si estas empezando",  "Si estás empezando",  "estas -> estas (2)"),
    ("ESP-07", "Inscribete",          "Inscríbete",          "Inscribete -> Inscribete"),
    ("ESP-08", "Comprension",         "Comprensión",         "Comprension -> Comprension"),
    ("ESP-09", "lo demas",            "lo demás",            "demas -> demas"),
    ("ESP-10", "es una guia",         "es una guía",         "guia -> guia"),
    ("ESP-11", "Veras las evaluaciones disponibles aparecer aquí",
                "Verás aquí las evaluaciones disponibles",
                                          "Veras -> Veras + reordenacion"),
    ("ESP-12", "Revisalo",            "Revísalo",            "Revisalo -> Revisalo"),
    ("ESP-13", "conseguir mas",       "conseguir más",       "mas -> mas"),
    # Concordancia
    ("CON-01", "Suma a tu progreso",  "Suman a tu progreso", "Suma -> Suman"),
    ("CON-02", "Aprobarlas desbloquea", "Aprobarla desbloquea", "Aprobarlas -> Aprobarla"),
    ("CON-03", "los logros desbloqueados", "tus logros desbloqueados", "los -> tus"),
    # Redaccion
    ("RED-01", "Esta es tu central de progreso", "Este es tu centro de progreso", "central -> centro / Esta -> Este"),
    ("RED-02", "Descargables en PDF", "Se pueden descargar en PDF", "reformulacion"),
    ("RED-03", "Sube con práctica",   "Sube con la práctica", "falta articulo"),
    ("RED-04", "10 min/día basta",    "Con 10 minutos al día basta", "reformulacion"),
    ("RED-05", "te sube en el ranking", "te hace subir en el ranking", "reformulacion"),
    ("RED-06", "Ya tienes 1 certificado", "Ya tienes un certificado", "1 -> un"),
    # Tipografia
    ("TIP-01", "B2...",               "B2…",                 "puntos suspensivos"),
]

MARCADORES_PANEL = ["Bienvenido/a a tu panel", "EL CAMINO DEL APRENDIZAJE", "Recorrido MCER"]
EXTENSIONES = {".py", ".html", ".htm", ".md", ".txt"}
EXCLUIR = {".git", "node_modules", "__pycache__", ".venv", "venv", "env",
           "migrations", ".pytest_cache", ".mypy_cache"}

def iter_archivos(raiz):
    for p in raiz.rglob("*"):
        if not p.is_file(): continue
        if any(part in EXCLUIR for part in p.parts): continue
        if p.suffix.lower() in EXTENSIONES: yield p

print(f"\n[1] Cargando archivos...")
archivos = list(iter_archivos(cwd))
contenidos = {}
for p in archivos:
    try: contenidos[p] = p.read_text(encoding="utf-8", errors="replace")
    except Exception as e: print(f"    [WARN] {p.relative_to(cwd)}: {e}")
print(f"    Archivos analizados: {len(contenidos)}")

print(f"\n[2] Localizando archivos del panel...")
archivos_panel = {}
for p, txt in contenidos.items():
    for m in MARCADORES_PANEL:
        if m in txt: archivos_panel.setdefault(p, set()).add(m)
if archivos_panel:
    for p, marks in archivos_panel.items():
        print(f"    {p.relative_to(cwd)}  ({len(marks)} marcadores)")
else:
    print(f"    [WARN] No se encontro panel. Buscar: {MARCADORES_PANEL}")

print(f"\n[3] Analizando {len(RESIDUALES)} residuales...")
resultados = []
for rid, viejo, nuevo, desc in RESIDUALES:
    hv = [p for p, t in contenidos.items() if viejo in t]
    hn = [p for p, t in contenidos.items() if nuevo != viejo and nuevo in t]
    estado = "PENDIENTE" if hv else ("CORREGIDO" if hn else "NO_ENCONTRADO")
    resultados.append({"id": rid, "viejo": viejo, "nuevo": nuevo, "desc": desc,
                       "hv": hv, "hn": hn, "estado": estado})

print(f"\n    {'ID':<8} {'ESTADO':<14} {'V':>3} {'N':>3}  DESCRIPCION")
print(f"    {'-'*8} {'-'*14} {'-'*3} {'-'*3}  {'-'*40}")
for r in resultados:
    print(f"    {r['id']:<8} {r['estado']:<14} {len(r['hv']):>3} {len(r['hn']):>3}  {r['desc']}")

pendientes = [r for r in resultados if r["estado"] == "PENDIENTE"]
corregidos = [r for r in resultados if r["estado"] == "CORREGIDO"]
no_enc     = [r for r in resultados if r["estado"] == "NO_ENCONTRADO"]
print(f"\n    Resumen: PENDIENTES={len(pendientes)}  CORREGIDOS={len(corregidos)}  NO_ENCONTRADOS={len(no_enc)}")

if pendientes:
    print(f"\n    [PENDIENTES] Ubicaciones:")
    for r in pendientes:
        print(f"\n      {r['id']}: '{r['viejo'][:50]}'")
        for p in r["hv"]: print(f"        - {p.relative_to(cwd)}")

if no_enc:
    print(f"\n    [INFO] NO_ENCONTRADOS:")
    for r in no_enc: print(f"      {r['id']}: '{r['viejo'][:50]}'")

print(f"\n[4] Render de /estudiante/")
checks_render = {}
try:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
    sys.path.insert(0, ".")
    import django; django.setup()
    from django.test import Client
    from django.contrib.auth import get_user_model
    U = get_user_model()
    u, _ = U.objects.get_or_create(username="diag_panel_est", defaults={"is_active": True})
    u.set_password("Test1234!"); u.save()
    try:
        c = Client()
        if c.login(username="diag_panel_est", password="Test1234!"):
            r = c.get("/estudiante/")
            print(f"    status: {r.status_code}")
            if r.status_code == 200:
                html = r.content.decode("utf-8", errors="replace")
                checks_render = {
                    "'Modulo' (con tilde)":         "Módulo" in html,
                    "'modulos' (sin tilde) NO":     "modulos" not in html,
                    "'Como leer' (con tilde)":      "Cómo leer" in html,
                    "'estas inscrito' NO":          "estas inscrito" not in html,
                    "'Inscribete' NO":              "Inscribete" not in html,
                    "'Comprension' NO":             "Comprension" not in html,
                    "'lo demas' NO":                "lo demas" not in html,
                    "'guia' sin tilde NO":          "es una guia" not in html,
                    "'Veras' NO":                   "Veras" not in html,
                    "'Revisalo' NO":                "Revisalo" not in html,
                    "'conseguir mas' NO":           "conseguir mas" not in html,
                    "'Suman a tu progreso'":        "Suman a tu progreso" in html,
                    "'Aprobarla desbloquea'":       "Aprobarla desbloquea" in html,
                    "'tus logros'":                 "tus logros" in html,
                    "'Este es tu centro'":          "Este es tu centro" in html,
                    "'Se pueden descargar'":        "Se pueden descargar" in html,
                    "'Sube con la practica'":       "Sube con la práctica" in html,
                    "'Con 10 minutos al dia'":      "Con 10 minutos al día" in html,
                    "'te hace subir en el ranking'": "te hace subir en el ranking" in html,
                    "'Ya tienes un certificado'":   "Ya tienes un certificado" in html,
                    "'B2…' (un caracter)":          "B2…" in html and "B2..." not in html,
                }
                print(f"\n    Checks en HTML renderizado:")
                for k, v in checks_render.items():
                    print(f"      [{'OK' if v else 'FAIL'}] {k}")
            else:
                print(f"    [WARN] Status {r.status_code}")
        else:
            print(f"    [WARN] Login fallo")
    finally:
        u.delete()
except Exception as e:
    print(f"    [SKIP] Django no configurado: {e}")

print(f"\n[5] VEREDICTO")
nfr = sum(1 for v in checks_render.values() if not v)
npe = len(pendientes)
if npe == 0 and nfr == 0:
    veredicto, msg = "COMPLETA", "Sin residuales. Nada que corregir."
elif npe == 0 and nfr > 0:
    veredicto, msg = "SOSPECHOSO", f"Fuentes limpias pero render falla ({nfr}). Revisar cache."
elif npe > 0:
    veredicto, msg = "PENDIENTE", f"{npe} residuales por corregir."
else:
    veredicto, msg = "INDETERMINADO", "No se pudo determinar."
print(f"    [{veredicto}] {msg}")
print(f"    Pendientes en fuentes: {npe}")
print(f"    Fallos en render:      {nfr}")

L = [
    "# Diagnostico: ortografia y redaccion del panel /estudiante/", "",
    f"**Generado:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
    f"**Veredicto:** {veredicto}",
    f"**Pendientes:** {npe}  ·  **Corregidos:** {len(corregidos)}  ·  **No encontrados:** {len(no_enc)}",
    "", "---", "", "## 1. Residuales", "",
    "| ID | Estado | Viejo | Nuevo | Descripcion |", "|---|---|---|---|---|",
]
for r in resultados:
    L.append(f"| {r['id']} | {r['estado']} | `{r['viejo'][:40]}` | `{r['nuevo'][:40]}` | {r['desc']} |")
L += ["", "---", "", "## 2. Ubicaciones de PENDIENTES", ""]
if pendientes:
    for r in pendientes:
        L.append(f"### {r['id']}: `{r['viejo']}` -> `{r['nuevo']}`"); L.append("")
        for p in r["hv"]: L.append(f"- `{p.relative_to(cwd)}`")
        L.append("")
else:
    L.append("_Sin pendientes._"); L.append("")
L += ["---", "", "## 3. Render /estudiante/", ""]
if checks_render:
    for k, v in checks_render.items(): L.append(f"- [{'x' if v else ' '}] {k}")
else:
    L.append("_No se pudo renderizar._")
L += ["", "---", "", "## 4. Veredicto", "", msg, ""]

OUT = cwd / "docs" / "DIAG_PANEL_ESTUDIANTE.md"
OUT.parent.mkdir(exist_ok=True)
OUT.write_text("\n".join(L), encoding="utf-8")
print(f"\n[6] Reporte: {OUT}  ({OUT.stat().st_size} bytes)")
print(); print("=" * 78); print(f"*** {veredicto} ***"); print("=" * 78)