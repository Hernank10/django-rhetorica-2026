import os, sys, platform, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE

print("=" * 70)
print("  DIAGNOSTICO DEL SISTEMA")
print("=" * 70)

# 1. SO
print(f"\n[1] Sistema:")
print(f"  OS:       {platform.system()} {platform.release()}")
print(f"  Version:  {platform.version()}")
print(f"  Arch:     {platform.machine()}")
print(f"  Python:   {platform.python_version()}")

# 2. Disco
print(f"\n[2] Disco C:")
total, used, free = shutil.disk_usage("C:\\")
print(f"  Total:    {total / (1024**3):.2f} GB")
print(f"  Usado:    {used / (1024**3):.2f} GB")
print(f"  Libre:    {free / (1024**3):.2f} GB")
print(f"  % Libre:  {100 * free / total:.1f}%")
if free / (1024**3) < 2:
    print("  [ALERTA] Menos de 2 GB libres: riesgo de fallos en Django/SQLite")
elif free / (1024**3) < 5:
    print("  [WARN] Menos de 5 GB libres: puede ir justo")
else:
    print("  [OK] Espacio suficiente")

# 3. Memoria RAM (via ctypes en Windows)
print(f"\n[3] Memoria RAM:")
try:
    import ctypes
    from ctypes import wintypes

    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [
            ("dwLength", wintypes.DWORD),
            ("dwMemoryLoad", wintypes.DWORD),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    stat = MEMORYSTATUSEX()
    stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))

    total_gb = stat.ullTotalPhys / (1024**3)
    avail_gb = stat.ullAvailPhys / (1024**3)
    pct = stat.dwMemoryLoad
    print(f"  Total:    {total_gb:.2f} GB")
    print(f"  Libre:    {avail_gb:.2f} GB")
    print(f"  Usado:    {pct:.1f}%")
    if avail_gb < 0.5:
        print("  [ALERTA] Menos de 500 MB libres: el sistema puede colgarse")
    elif avail_gb < 1:
        print("  [WARN] Menos de 1 GB libre: riesgo de swap intenso")
    else:
        print("  [OK] Memoria suficiente")
except Exception as e:
    print(f"  [ERROR] No se pudo leer memoria: {e}")

# 4. Procesos Python / Django
print(f"\n[4] Procesos Python / Django / PostgreSQL / SQLite:")
import subprocess
try:
    r = subprocess.run(
        ["tasklist", "/FO", "CSV", "/NH"],
        capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    lines = r.stdout.splitlines()
    for line in lines:
        low = line.lower()
        if "python" in low or "django" in low or "postgres" in low or "sqlite" in low or "node" in low:
            print(f"  {line}")
except Exception as e:
    print(f"  [ERROR] {e}")

print("\n" + "=" * 70)
print("  FIN")
print("=" * 70)