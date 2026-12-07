"""
_fix_guia_cert_residual.py
Corrige los 11 residuales de la guia de certificados que quedaron tras
el fix principal.

Toca 3 fuentes:
  - docs/GUIA_CERTIFICADOS.md           (residuales 3-11)
  - core/templates/core/lectura/guia_certificados.html   (residual 1)
  - core/views_lectura.py               (residual 2)

DRY-RUN por defecto. --apply para aplicar.
Soporta --skip-version para no tocar v3.4.6.
"""
import sys
import re
import ast
import shutil
import subprocess
from pathlib import Path
from datetime import datetime

print("=" * 78)
print("FIX RESIDUAL: guia de certificados (11 items)")
print("=" * 78)

DRY_RUN = "--apply" not in sys.argv
SKIP_VERSION = "--skip-version" in sys.argv

print(f"Modo: {'APLICAR' if not DRY_RUN else 'DRY-RUN'}")
if SKIP_VERSION:
    print(f"Version: no se toca v3.4.6 (flag --skip-version)")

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
# CAMBIOS exactos (str -> str, no regex)
# ══════════════════════════════════════════════════════════════════

# ── MD: reemplazos exactos (frase completa, no palabra aislada) ──
MD_REEMPLAZOS = [
    # pilot -> piloto (2 ocurrencias)
    ("en fase de pilot", "en fase piloto"),
    ("En el pilot se han emitido", "En el piloto se han emitido"),
    ("en el pilot se han emitido", "en el piloto se han emitido"),

    # esta/estas como verbos (residuales del script anterior)
    ("el código esta en la BD y en el PDF",
     "el código está en la BD y en el PDF"),
    ("no estas en grupo Estudiante",
     "no estás en grupo Estudiante"),

    # FAQ: ¿Si -> ¿Y si (mas natural)
    ("¿Si pierdo el PDF?", "¿Y si pierdo el PDF?"),
    ("¿Si no estoy en grupo Estudiante?",
     "¿Y si no estoy en grupo Estudiante?"),

    # Si condicional vs Si afirmativo
    ("¿Varios certificados? Si, si hay varios tipos",
     "¿Varios certificados? Sí, si hay varios tipos"),

    # Cierre: Si -> Sí, "si" -> "sí"
    ('Si todo es "si" y sigues sin certificado',
     'Sí todo es "sí" y sigues sin certificado'),
]

# ── MD: version (opcional, controlado por --skip-version) ──
VERSION_REEMPLAZO = ("(v3.4.6)", "(v3.4.7)")

# ── Template: breadcrumb + cualquier "Guia de certificados" ──
TPL_REEMPLAZOS = [
    ("Guia de certificados", "Guía de certificados"),
    ("Guia de certificación", "Guía de certificación"),
]

# ── Vista: titulo y fallback ──
VIEW_REEMPLAZOS = [
    ('"Guia para obtener certificados"', '"Guía para obtener certificados"'),
    ('"Guia no disponible"', '"Guía no disponible"'),
    ('"La guia aun no esta disponible', '"La guía aún no está disponible'),
]

# ══════════════════════════════════════════════════════════════════
# Funciones
# ══════════════════════════════════════════════════════════════════
def aplicar_reemplazos_md(texto, reemplazos, skip_version=False):
    """Aplica lista de (old, new) a texto. Devuelve (nuevo, cambios_aplicados, no_encontrados)."""
    cambios = []
    no_encontrados = []
    nuevo = texto
    for old, new in reemplazos:
        if old in nuevo:
            nuevo = nuevo.replace(old, new)
            cambios.append((old, new, nuevo.count(new)))
        else:
            no_encontrados.append(old)
    if not skip_version:
        old_v, new_v = VERSION_REEMPLAZO
        if old_v in nuevo:
            n = nuevo.count(old_v)
            nuevo = nuevo.replace(old_v, new_v)
            cambios.append((old_v, new_v, n))
    return nuevo, cambios, no_encontrados


def aplicar_reemplazos_view(src, reemplazos):
    """
    Aplica reemplazos al source de la vista.
    Verifica con ast.parse ANTES de escribir.
    Si algo falla, retorna el source original.
    """
    nuevo = src
    cambios = []
    for old, new in reemplazos:
        if old in nuevo:
            nuevo = nuevo.replace(old, new)
            cambios.append((old, new))

    # Verificar AST
    try:
        ast.parse(nuevo)
    except SyntaxError as e:
        return src, [], f"AST rota: {e}"

    return nuevo, cambios, None

# ══════════════════════════════════════════════════════════════════
# ANALISIS por archivo
# ══════════════════════════════════════════════════════════════════
print(f"\n[1] Analizando cada fuente")

# ── MD ────────────────────────────────────────────────────────────
md_src = MD_PATH.read_text(encoding="utf-8")
md_nuevo, md_cambios, md_no_encontrados = aplicar_reemplazos_md(
    md_src, MD_REEMPLAZOS, skip_version=SKIP_VERSION
)

print(f"\n    [MD] {MD_PATH.name}")
print(f"         tamano: {len(md_src)} -> {len(md_nuevo)} chars")
print(f"         cambios: {len(md_cambios)}")
for old, new, n in md_cambios:
    print(f"           x{n}: {old[:60]} -> {new[:60]}")
if md_no_encontrados:
    print(f"         no encontrados ({len(md_no_encontrados)}):")
    for old in md_no_encontrados:
        print(f"           {old[:60]}")

# ── Template ─────────────────────────────────────────────────────
tpl_src = TPL_PATH.read_text(encoding="utf-8")
tpl_nuevo, tpl_cambios, tpl_no_encontrados = aplicar_reemplazos_md(
    tpl_src, TPL_REEMPLAZOS
)

print(f"\n    [TPL] {TPL_PATH.relative_to(cwd)}")
print(f"          tamano: {len(tpl_src)} -> {len(tpl_nuevo)} chars")
print(f"          cambios: {len(tpl_cambios)}")
for old, new, n in tpl_cambios:
    print(f"            x{n}: {old} -> {new}")
if tpl_no_encontrados:
    print(f"          no encontrados: {tpl_no_encontrados}")

# ── View ─────────────────────────────────────────────────────────
view_src = VIEW_PATH.read_text(encoding="utf-8")
view_nuevo, view_cambios, view_err = aplicar_reemplazos_view(
    view_src, VIEW_REEMPLAZOS
)

print(f"\n    [VIEW] {VIEW_PATH.name}")
print(f"           tamano: {len(view_src)} -> {len(view_nuevo)} chars")
if view_err:
    print(f"           [FAIL] {view_err}")
else:
    print(f"           cambios: {len(view_cambios)}")
    for old, new in view_cambios:
        print(f"             {old[:60]} -> {new[:60]}")

# ══════════════════════════════════════════════════════════════════
# APLICAR
# ══════════════════════════════════════════════════════════════════
print(f"\n[2] {'APLICANDO' if not DRY_RUN else 'DRY-RUN'}")

total = len(md_cambios) + len(tpl_cambios) + (len(view_cambios) if not view_err else 0)

if total == 0:
    print(f"    [SKIP] Nada que cambiar (idempotente).")
    sys.exit(0)

print(f"    Cambios totales: {total}")

if DRY_RUN:
    print(f"\n    [DRY-RUN] No se escribio nada.")
    print(f"    Aplicar con: python scripts\\_fix_guia_cert_residual.py --apply")
    if SKIP_VERSION:
        print(f"    (version sin tocar por --skip-version)")
    sys.exit(0)

# Backups
ts = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_dir = cwd / "docs" / "backups" / f"guia_residual_{ts}"
backup_dir.mkdir(parents=True, exist_ok=True)
print(f"\n    Backups: {backup_dir}")

def backup(p):
    bak = backup_dir / p.name
    shutil.copy2(p, bak)
    return bak

# Escribir MD
if md_cambios:
    backup(MD_PATH)
    MD_PATH.write_text(md_nuevo, encoding="utf-8")
    print(f"    [OK] {MD_PATH.name}  {len(md_cambios)} cambios")

# Escribir TPL
if tpl_cambios:
    backup(TPL_PATH)
    TPL_PATH.write_text(tpl_nuevo, encoding="utf-8")
    print(f"    [OK] {TPL_PATH.name}  {len(tpl_cambios)} cambios")

# Escribir VIEW
if view_cambios and not view_err:
    backup(VIEW_PATH)
    VIEW_PATH.write_text(view_nuevo, encoding="utf-8")
    print(f"    [OK] {VIEW_PATH.name}  {len(view_cambios)} cambios")

# ══════════════════════════════════════════════════════════════════
# VERIFICAR: manage.py check
# ══════════════════════════════════════════════════════════════════
print(f"\n[3] manage.py check")
r = subprocess.run(
    [sys.executable, "manage.py", "check"],
    capture_output=True, text=True
)
if r.returncode != 0:
    print(f"    [FAIL]")
    print(r.stdout)
    print(r.stderr)
    print(f"\n    Rollback: copia los .bak de {backup_dir}")
    sys.exit(1)
print(f"    [OK] pasa")

# ══════════════════════════════════════════════════════════════════
# VERIFICAR: re-renderizar
# ══════════════════════════════════════════════════════════════════
print(f"\n[4] Re-renderizando /lectura/guia-certificados/")

import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")

# Recargar el modulo de la vista si cambio
if view_cambios and not view_err:
    import importlib
    mod = sys.modules.get("core.views_lectura")
    if mod:
        try:
            importlib.reload(mod)
        except Exception as e:
            print(f"    [WARN] No se pudo recargar views_lectura: {e}")

import django
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()

test_user, _ = User.objects.get_or_create(
    username="test_guia_residual",
    defaults={"is_active": True}
)
test_user.set_password("Test1234!")
test_user.save()

try:
    c = Client()
    c.login(username="test_guia_residual", password="Test1234!")
    r = c.get("/lectura/guia-certificados/")

    print(f"    status: {r.status_code}")
    if r.status_code == 200:
        html = r.content.decode("utf-8", errors="replace")

        # Verificar residuales
        checks = {
            "Breadcrumb 'Guía de certificados'":  "Guía de certificados" in html,
            "H1 'Guía para obtener certificados'": "Guía para obtener certificados" in html,
            "No 'Guia de certificados' (sin tilde)": "Guia de certificados" not in html,
            "No 'Guia para obtener' (sin tilde)": "Guia para obtener" not in html,
            "piloto (no pilot)": "piloto" in html,
            "el código está en la BD": "el código está en la BD" in html,
            "no estás en grupo Estudiante": "no estás en grupo Estudiante" in html,
            "¿Y si pierdo el PDF?": "¿Y si pierdo el PDF?" in html,
            "¿Y si no estoy en grupo Estudiante?": "¿Y si no estoy en grupo Estudiante?" in html,
            "Sí, si hay varios tipos": "Sí, si hay varios tipos" in html,
            "Sí todo es \"sí\"": 'Sí todo es "sí"' in html,
        }
        if not SKIP_VERSION:
            checks["v3.4.7 (unificado)"] = "(v3.4.7)" in html

        for k, v in checks.items():
            print(f"    [{'OK' if v else 'FAIL'}] {k}")

        fails = [k for k, v in checks.items() if not v]
        if fails:
            print(f"\n    [WARN] {len(fails)} checks fallaron. Revisar el HTML.")
        else:
            print(f"\n    [OK] Todos los checks pasan")
finally:
    test_user.delete()

# ══════════════════════════════════════════════════════════════════
# REPORTE
# ══════════════════════════════════════════════════════════════════
print()
print("=" * 78)
print(f"*** FIX RESIDUAL COMPLETADO: {total} cambios ***")
print("=" * 78)
print()
print("Resumen:")
print(f"  MD:     {len(md_cambios)} cambios")
print(f"  TPL:    {len(tpl_cambios)} cambios")
print(f"  VIEW:   {len(view_cambios) if not view_err else 'sin cambios (error AST)'} cambios")
if not SKIP_VERSION:
    print(f"  Version: v3.4.6 -> v3.4.7")
print()
print(f"Backup en: {backup_dir}")