"""
_diag_guia_cert_estado.py
Auditoria del estado actual de la guia de certificados antes de Fase 6.

Verifica los 11 residuales en las 3 fuentes:
  - docs/GUIA_CERTIFICADOS.md
  - core/templates/core/lectura/guia_certificados.html
  - core/views_lectura.py

Y re-renderiza /lectura/guia-certificados/ para confirmar el estado real.

Solo lectura. Genera docs/DIAG_GUIA_CERT_ESTADO.md
"""
import sys
import re
from pathlib import Path
from datetime import datetime

print("=" * 78)
print("DIAGNOSTICO: estado de la guia de certificados")
print("=" * 78)

cwd = Path.cwd()
MD_PATH   = cwd / "docs" / "GUIA_CERTIFICADOS.md"
TPL_PATH  = cwd / "core" / "templates" / "core" / "lectura" / "guia_certificados.html"
VIEW_PATH = cwd / "core" / "views_lectura.py"

for p, label in [(MD_PATH, "MD"), (TPL_PATH, "TPL"), (VIEW_PATH, "VIEW")]:
    if not p.exists():
        print(f"[FAIL] No existe {label}: {p}")
        sys.exit(1)
    print(f"    [{label}] {p.relative_to(cwd)}  ({p.stat().st_size} bytes)")

# ══════════════════════════════════════════════════════════════════
# Los 11 residuales: (id, fuente, viejo, nuevo, descripcion)
# ══════════════════════════════════════════════════════════════════
RESIDUALES = [
    # MD (8)
    ("MD-01", "MD",   "en fase de pilot",
                     "en fase piloto",
                     "pilot -> piloto"),
    ("MD-02", "MD",   "En el pilot se han emitido",
                     "En el piloto se han emitido",
                     "pilot -> piloto (mayuscula)"),
    ("MD-03", "MD",   "el código esta en la BD",
                     "el código está en la BD",
                     "esta -> está (verbo)"),
    ("MD-04", "MD",   "no estas en grupo Estudiante",
                     "no estás en grupo Estudiante",
                     "estas -> estás (verbo)"),
    ("MD-05", "MD",   "¿Si pierdo el PDF?",
                     "¿Y si pierdo el PDF?",
                     "¿Si -> ¿Y si"),
    ("MD-06", "MD",   "¿Si no estoy en grupo Estudiante?",
                     "¿Y si no estoy en grupo Estudiante?",
                     "¿Si -> ¿Y si"),
    ("MD-07", "MD",   "¿Varios certificados? Si, si hay varios tipos",
                     "¿Varios certificados? Sí, si hay varios tipos",
                     "Si -> Sí (afirmativo)"),
    ("MD-08", "MD",   'Si todo es "si" y sigues sin certificado',
                     'Sí todo es "sí" y sigues sin certificado',
                     "Si -> Sí (2x)"),
    # Template (1)
    ("TPL-01", "TPL", "Guia de certificados",
                      "Guía de certificados",
                      "Guia -> Guía (breadcrumb)"),
    # Vista (2)
    ("VIEW-01", "VIEW", '"Guia para obtener certificados"',
                        '"Guía para obtener certificados"',
                        "Guia -> Guía (titulo)"),
    ("VIEW-02", "VIEW", '"Guia no disponible"',
                        '"Guía no disponible"',
                        "Guia -> Guía (fallback)"),
    # Version (opcional)
    ("VER-01", "MD", "(v3.4.6)", "(v3.4.7)",
                     "coherencia con tag v3.4.7"),
]

# ══════════════════════════════════════════════════════════════════
# Cargar las 3 fuentes
# ══════════════════════════════════════════════════════════════════
print(f"\n[1] Analizando 11 residuales en las 3 fuentes")

md_text   = MD_PATH.read_text(encoding="utf-8")
tpl_text  = TPL_PATH.read_text(encoding="utf-8")
view_text = VIEW_PATH.read_text(encoding="utf-8")

fuentes = {"MD": md_text, "TPL": tpl_text, "VIEW": view_text}

# Para cada residual: buscar viejo y nuevo
resultados = []
for rid, fuente, viejo, nuevo, desc in RESIDUALES:
    src = fuentes[fuente]
    n_viejo = src.count(viejo)
    n_nuevo = src.count(nuevo)

    if n_viejo > 0:
        estado = "PENDIENTE"    # aun esta el viejo
    elif n_nuevo > 0:
        estado = "CORREGIDO"    # ya esta el nuevo
    else:
        estado = "NO_ENCONTRADO"  # ni viejo ni nuevo

    resultados.append({
        "id": rid,
        "fuente": fuente,
        "viejo": viejo,
        "nuevo": nuevo,
        "desc": desc,
        "n_viejo": n_viejo,
        "n_nuevo": n_nuevo,
        "estado": estado,
    })

# ── Reporte por residual ─────────────────────────────────────────
print(f"\n    {'ID':<7} {'FUENTE':<5} {'ESTADO':<14} {'VIEJO':>5} {'NUEVO':>5}  DESCRIPCION")
print(f"    {'-'*7} {'-'*5} {'-'*14} {'-'*5} {'-'*5}  {'-'*40}")

for r in resultados:
    print(f"    {r['id']:<7} {r['fuente']:<5} {r['estado']:<14} "
          f"{r['n_viejo']:>5} {r['n_nuevo']:>5}  {r['desc']}")

# ── Contadores ──────────────────────────────────────────────────
pendientes = [r for r in resultados if r["estado"] == "PENDIENTE"]
corregidos = [r for r in resultados if r["estado"] == "CORREGIDO"]
no_enc     = [r for r in resultados if r["estado"] == "NO_ENCONTRADO"]

print(f"\n    Resumen:")
print(f"      PENDIENTES (falta corregir):  {len(pendientes)}")
print(f"      CORREGIDOS (ya estan):        {len(corregidos)}")
print(f"      NO_ENCONTRADOS (revisar):     {len(no_enc)}")

if no_enc:
    print(f"\n    [WARN] Residuales NO_ENCONTRADOS (ni viejo ni nuevo):")
    for r in no_enc:
        print(f"      {r['id']} ({r['fuente']}): '{r['viejo'][:50]}'")
    print(f"      -> El texto pudo cambiar. Revisar manualmente.")

# ══════════════════════════════════════════════════════════════════
# Re-renderizar para ver el estado real
# ══════════════════════════════════════════════════════════════════
print(f"\n[2] Re-renderizando /lectura/guia-certificados/")

import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()

test_user, _ = User.objects.get_or_create(
    username="diag_guia_estado",
    defaults={"is_active": True}
)
test_user.set_password("Test1234!")
test_user.save()

checks_render = {}
try:
    c = Client()
    c.login(username="diag_guia_estado", password="Test1234!")
    r = c.get("/lectura/guia-certificados/")

    print(f"    status: {r.status_code}")

    if r.status_code == 200:
        html = r.content.decode("utf-8", errors="replace")

        # Checks en el HTML renderizado
        checks_render = {
            "Breadcrumb 'Guía' (con tilde)":     "Guía de certificados" in html,
            "Breadcrumb 'Guia' (sin tilde) NO":  "Guia de certificados" not in html,
            "H1 'Guía para obtener'":            "Guía para obtener certificados" in html,
            "H1 'Guia para obtener' NO":         "Guia para obtener" not in html,
            "'piloto' (no 'pilot')":             "piloto" in html and "de pilot" not in html,
            "el código está en la BD":           "el código está en la BD" in html,
            "no estás en grupo Estudiante":      "no estás en grupo Estudiante" in html,
            "¿Y si pierdo el PDF?":              "¿Y si pierdo el PDF?" in html,
            "¿Y si no estoy en grupo?":          "¿Y si no estoy en grupo Estudiante?" in html,
            "Sí, si hay varios tipos":           "Sí, si hay varios tipos" in html,
            'Sí todo es "sí"':                   'Sí todo es "sí"' in html,
            "v3.4.7 (no v3.4.6)":                "(v3.4.7)" in html and "(v3.4.6)" not in html,
        }

        print(f"\n    Checks en HTML renderizado:")
        for k, v in checks_render.items():
            print(f"      [{'OK' if v else 'FAIL'}] {k}")

finally:
    test_user.delete()


# ══════════════════════════════════════════════════════════════════
# VEREDICTO
# ══════════════════════════════════════════════════════════════════
print(f"\n[3] VEREDICTO")

# Decidir estado global
n_fallos_render = sum(1 for v in checks_render.values() if not v)
n_pendientes_md = len(pendientes)

if n_fallos_render == 0:
    veredicto = "COMPLETA"
    msg = "La guia ya esta 100% corregida. Fase 6 no es necesaria."
elif n_pendientes_md == 0:
    veredicto = "SOSPECHOSO"
    msg = "El MD ya no tiene residuales, pero el render falla. Revisar cache."
elif n_pendientes_md <= 3:
    veredicto = "CASI"
    msg = f"Quedan {n_pendientes_md} residuales en el MD. Aplicar Fase 6."
else:
    veredicto = "PENDIENTE"
    msg = f"Quedan {n_pendientes_md} residuales en el MD. Aplicar Fase 6."

print(f"    [{veredicto}] {msg}")
print(f"    Pendientes en fuentes:     {n_pendientes_md}")
print(f"    Fallos en render:          {n_fallos_render}")

if pendientes:
    print(f"\n    Accion sugerida:")
    print(f"      python scripts\\_fix_guia_cert_residual.py            (dry-run)")
    print(f"      python scripts\\_fix_guia_cert_residual.py --apply    (aplicar)")


# ══════════════════════════════════════════════════════════════════
# REPORTE MARKDOWN
# ══════════════════════════════════════════════════════════════════
L = [
    "# Diagnostico: estado de la guia de certificados",
    "",
    f"**Generado:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
    f"**Veredicto:** {veredicto}",
    f"**Pendientes:** {n_pendientes_md}  ·  **Corregidos:** {len(corregidos)}",
    "",
    "---",
    "",
    "## 1. Residuales por fuente",
    "",
    "| ID | Fuente | Estado | Viejo | Nuevo | Descripcion |",
    "|---|---|---|---|---|---|",
]
for r in resultados:
    L.append(f"| {r['id']} | {r['fuente']} | {r['estado']} | "
             f"`{r['viejo'][:40]}` | `{r['nuevo'][:40]}` | {r['desc']} |")

L += ["", "---", "", "## 2. Checks en HTML renderizado", ""]
for k, v in checks_render.items():
    L.append(f"- [{'x' if v else ' '}] {k}")

L += ["", "---", "", "## 3. Veredicto", "", msg, ""]
if pendientes:
    L.append("**Comandos para aplicar Fase 6:**")
    L.append("")
    L.append("```powershell")
    L.append("python scripts\\_fix_guia_cert_residual.py")
    L.append("python scripts\\_fix_guia_cert_residual.py --apply")
    L.append("```")

OUT = cwd / "docs" / "DIAG_GUIA_CERT_ESTADO.md"
OUT.parent.mkdir(exist_ok=True)
OUT.write_text("\n".join(L), encoding="utf-8")
print(f"\n[4] Reporte: {OUT}")
print(f"           {OUT.stat().st_size} bytes, {len(L)} lineas")

print()
print("=" * 78)
print(f"*** {veredicto} ***")
print("=" * 78)