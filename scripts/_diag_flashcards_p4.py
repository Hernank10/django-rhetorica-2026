"""_diag_flashcards_p4.py - Variables Django con tildes en el template"""
import sys, re
from pathlib import Path

cwd = Path.cwd()
TPL = cwd / "core" / "templates" / "core" / "lectura" / "flashcards_lectura.html"
txt = TPL.read_bytes().decode("utf-8")

print("=" * 78)
print("DIAG p4: variables Django con tildes")
print("=" * 78)

# [1] Todas las {{ ... }} en el template
print("\n[1] TODAS las variables {{ ... }} con número de línea\n")
rotas = []
ok = []
for m in re.finditer(r"\{\{\s*([^}]+?)\s*\}\}", txt):
    line_no = txt[:m.start()].count('\n') + 1
    expr = m.group(1)
    tiene_tilde = bool(re.search(r"[áéíóúñÁÉÍÓÚÑ]", expr))
    if tiene_tilde:
        rotas.append((line_no, expr))
    else:
        ok.append((line_no, expr))

print(f"ROTAS (con tildes, Django no las resuelve) → {len(rotas)}")
for line_no, expr in rotas:
    print(f"  L{line_no}: {{{{ {expr} }}}}")

print(f"\nOK (sin tildes, Django las resuelve) → {len(ok)}")
for line_no, expr in ok[:15]:
    print(f"  L{line_no}: {{{{ {expr} }}}}")

# [2] Variables que pasa el contexto (según la vista)
print("\n[2] Variables que pasa el contexto (views_lectura.py, L296-L306)")
print("  tecnica, progreso, pendientes, total, completadas, nivel, proceso, modo, textos_practica")

# [3] Mapeo esperado: variable rota → variable correcta
print("\n[3] Reemplazos sugeridos (dentro de {{ }}):\n")
MAPEO = [
    ("técnica", "tecnica"),
    ("número", "numero"),
    ("nivel_mcer", "nivel_mcer"),  # sin tilde, pero por si acaso
    ("título", "titulo"),
    ("teoría", "teoria"),
    ("explicación", "explicacion"),
    ("regla", "regla"),
    ("ejemplo_correcto", "ejemplo_correcto"),
    ("ejemplo_incorrecto", "ejemplo_incorrecto"),
]
for viejo, nuevo in MAPEO:
    if viejo != nuevo:
        print(f"  '{viejo}' → '{nuevo}'")

# [4] Preview del fix
print("\n[4] Preview de los cambios que se aplicarían\n")
for line_no, expr in rotas:
    fixed = expr
    for viejo, nuevo in MAPEO:
        fixed = fixed.replace(viejo, nuevo)
    print(f"  L{line_no}: {{{{ {expr} }}}} → {{{{ {fixed} }}}}")

# [5] Resumen
print(f"\n[5] Resumen: {len(rotas)} variables rotas → {len(ok)} correctas")