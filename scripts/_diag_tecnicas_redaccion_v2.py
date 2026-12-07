"""
_diag_tecnicas_redaccion_v2.py
Confirma la causa raiz del bug en /redaccion/tecnicas/.

1. ¿Existe EjercicioLinguistico? ¿Cuántos con es_redaccion=True?
2. ¿Existe otro modelo con campo es_redaccion?
3. ¿TecnicaSintactica es realmente "redaccion"? (bloques, categorias)
4. ¿Qué campos espera el template core/redaccion/tecnicas.html?
"""
import sys, os, re
from pathlib import Path

print("=" * 78)
print("DIAGNOSTICO v2: tecnicas de redaccion")
print("=" * 78)

cwd = Path.cwd()
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_retorica.settings.dev")
sys.path.insert(0, ".")
import django
django.setup()

from django.apps import apps

# [1] ¿Existe EjercicioLinguistico?
print(f"\n[1] Modelo 'EjercicioLinguistico'")
modelo = None
for m in apps.get_models():
    if m.__name__ == "EjercicioLinguistico":
        modelo = m
        break

if not modelo:
    print(f"    [FAIL] NO EXISTE como modelo Django registrado")
    print(f"    El view haria apps.get_model() -> LookupError")
    print(f"    ... pero el view corre sin error. ¿Quizas apps.get_model devuelve None y filter falla silencioso?")
else:
    print(f"    [OK] Existe: {modelo._meta.label}")
    print(f"    TOTAL: {modelo.objects.count()}")
    campos = [f.name for f in modelo._meta.fields]
    print(f"    Campos: {campos}")
    if "es_redaccion" in campos:
        n_red = modelo.objects.filter(es_redaccion=True).count()
        n_sin = modelo.objects.filter(es_redaccion=False).count()
        print(f"    es_redaccion=True:  {n_red}")
        print(f"    es_redaccion=False: {n_sin}")
    if "tipo_redaccion" in campos:
        from django.db.models import Count
        tipos = modelo.objects.values("tipo_redaccion").annotate(n=Count("id"))
        print(f"    Por tipo_redaccion:")
        for t in tipos:
            print(f"      {t['tipo_redaccion']!r}: {t['n']}")

# [2] Modelos con es_redaccion
print(f"\n[2] Modelos con campo 'es_redaccion'")
found_es_red = []
for m in apps.get_models():
    if any(f.name == "es_redaccion" for f in m._meta.fields):
        try:
            n = m.objects.count()
            n_red = m.objects.filter(es_redaccion=True).count()
            found_es_red.append((m, n, n_red))
            print(f"    {m._meta.label:<35} total={n:<5} es_redaccion=True={n_red}")
        except Exception as e:
            print(f"    {m._meta.label}: [ERR] {e}")
if not found_es_red:
    print(f"    (ningun modelo tiene 'es_redaccion')")

# [3] TecnicaSintactica: ¿es redaccion?
print(f"\n[3] TecnicaSintactica: ¿es el modelo de redaccion?")
try:
    Ts = apps.get_model("core", "TecnicaSintactica")
    from django.db.models import Count
    total = Ts.objects.count()
    print(f"    TOTAL: {total}")
    bloques = Ts.objects.values("bloque").annotate(n=Count("id")).order_by("bloque")
    print(f"    Por bloque:")
    for b in bloques:
        print(f"      {b['bloque']!r}: {b['n']}")
    print(f"    Muestras de titulos (10 primeros):")
    for t in Ts.objects.order_by("numero")[:10]:
        print(f"      #{t.numero:>3} [{t.bloque}] {t.titulo[:60]}")
except Exception as e:
    print(f"    [ERR] {e}")

# [4] ¿Hay otro modelo con 120 registros?
print(f"\n[4] Modelos con exactamente 100-130 registros")
for m in apps.get_models():
    try:
        n = m.objects.count()
        if 100 <= n <= 130:
            print(f"    {m._meta.label:<40} {n}")
    except Exception:
        pass

# [5] Template: ¿qué campos usa?
print(f"\n[5] Template core/redaccion/tecnicas.html")
tpl = cwd / "core" / "templates" / "core" / "redaccion" / "tecnicas.html"
if tpl.exists():
    content = tpl.read_text(encoding="utf-8", errors="replace")
    print(f"    {tpl.stat().st_size} bytes")
    # Buscar variables de tecnica
    vars_tec = set(re.findall(r"t\.(\w+)", content))
    print(f"    Variables t.X usadas: {sorted(vars_tec)}")
    # Buscar campos de tabla
    ths = re.findall(r"<th[^>]*>([^<]+)</th>", content)
    print(f"    Headers tabla: {[th.strip() for th in ths]}")
    # Buscar t. en filas
    trs = re.findall(r"<tr[^>]*>.*?</tr>", content, re.DOTALL)
    print(f"    <tr> en template: {len(trs)}")
else:
    print(f"    [FAIL] No existe")

# [6] ¿Existe 'redaccion' en los data files?
print(f"\n[6] Archivos data/*.py con 'redaccion' o 'TecnicaSintactica'")
for py in (cwd / "core" / "data").glob("*.py"):
    try:
        content = py.read_text(encoding="utf-8", errors="replace")
        if "TecnicaSintactica" in content or "redaccion" in content.lower():
            n_chars = len(content)
            n_red = content.lower().count("redaccion")
            print(f"    {py.name:<35} {n_chars} chars, {n_red} 'redaccion'")
    except Exception:
        pass

# [7] VEREDICTO
print(f"\n[7] VEREDICTO")

if not modelo:
    print("    [BUG-TIPO-A] EjercicioLinguistico NO existe")
    print("    -> El view esta muerto. Hay que reescribirlo con TecnicaSintactica")
elif modelo and modelo.objects.filter(es_redaccion=True).count() == 0:
    print("    [BUG-TIPO-B] EjercicioLinguistico existe pero vacio")
    print("    -> Hay que sembrar datos o migrar de otro modelo")
elif not found_es_red:
    print("    [BUG-TIPO-C] Ningun modelo tiene es_redaccion=True")
    print("    -> El field es_redaccion quedo obsoleto")
else:
    print("    [INVESTIGAR] Hay datos con es_redaccion. Revisar query")

print()
print("=" * 78)
print("*** FIN ***")
print("=" * 78)