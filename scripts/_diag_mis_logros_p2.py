"""_diag_mis_logros_p2.py - Investigar LOG-01, tarjeta points, tabla hardcoded"""
import sys, re
from pathlib import Path

cwd = Path.cwd()
TPL = cwd / "core" / "templates" / "core" / "estudiante" / "mis_logros.html"
txt = TPL.read_bytes().decode("utf-8")

print("=" * 78)
print("DIAGNOSTICO FINAL: mis_logros.html")
print("=" * 78)

# [1] LOG-01: buscar 'posicion' case-insensitive con contexto
print(f"\n[1] LOG-01: 'posicion' / 'posición' en el template\n")
for m in re.finditer(r'.{0,80}posici[oó]n.{0,80}', txt, re.IGNORECASE):
    ctx = m.group(0).replace('\r', '\\r').replace('\n', '\\n')
    print(f"  {ctx!r}")
for m in re.finditer(r'.{0,60}ranking.{0,60}', txt, re.IGNORECASE):
    ctx = m.group(0).replace('\r', '\\r').replace('\n', '\\n')
    print(f"  (ranking) {ctx!r}")

# [2] Tarjeta points: buscar contexto de 'Primera técnica' y vecinos
print(f"\n[2] Tarjeta: 'Primera técnica' / 'Aprendiz' / 'B1 alcanzado' con contexto\n")
for pat in ["Primera t", "Aprendiz MCER", "B1 alcanzado", "B2 alcanzado", "C1 alcanzado", "Recorrido MCER"]:
    for m in re.finditer(r'.{0,50}' + re.escape(pat) + r'.{0,200}', txt, re.DOTALL):
        ctx = m.group(0).replace('\r', '\\r').replace('\n', '\\n')[:250]
        print(f"  [{pat}] {ctx!r}")
        break  # solo el primero

# [3] Buscar 'puntos' como variable Django o hardcoded
print(f"\n[3] Donde se renderiza 'puntos' / 'pts'\n")
for m in re.finditer(r'.{0,60}(?:\{\{\s*\w*puntos\w*\s*\}\}|\d+\s*pts|puntos_\w+).{0,60}', txt, re.DOTALL | re.IGNORECASE):
    ctx = m.group(0).replace('\r', '\\r').replace('\n', '\\n')
    print(f"  {ctx!r}")

# [4] Tabla hardcoded: contexto de C1 y C2
print(f"\n[4] Tabla hardcoded: contexto de 'C1' y 'C2'\n")
for pat in [r'\bC1\b', r'\bC2\b', r'500', r'900']:
    for m in re.finditer(r'.{0,60}' + pat + r'.{0,80}', txt, re.DOTALL):
        ctx = m.group(0).replace('\r', '\\r').replace('\n', '\\n')[:180]
        print(f"  [{pat}] {ctx!r}")
        break

# [5] Buscar property/method 'puntos' en el modelo
print(f"\n[5] Buscar 'def puntos' / 'puntos' en core/models.py\n")
mod = (cwd / "core" / "models.py").read_text(encoding="utf-8", errors="replace")
for m in re.finditer(r'.{0,80}(?:def\s+puntos|property|puntos_otorgados|award).{0,120}', mod, re.DOTALL | re.IGNORECASE):
    ctx = m.group(0).replace('\n', '\\n')[:220]
    print(f"  {ctx!r}")

# [6] Buscar 'logros' en la vista
print(f"\n[6] Vista: 'logro' / 'puntos' en views_estudiante.py\n")
v = cwd / "core" / "views_estudiante.py"
if v.exists():
    vt = v.read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(r'.{0,80}(?:logro|Logro).{0,120}', vt, re.DOTALL)[:5]:
        ctx = m.group(0).replace('\n', '\\n')[:220]
        print(f"  {ctx!r}")