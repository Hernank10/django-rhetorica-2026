import urllib.request
import sys
from pathlib import Path

url = "https://github.com/seaweedfs/seaweedfs/releases/latest/download/weed.exe"
dest = Path(r"E:\tools\seaweedfs\weed.exe")
dest.parent.mkdir(parents=True, exist_ok=True)

print(f"Descargando {url} ...")
try:
    urllib.request.urlretrieve(url, dest)
except Exception as e:
    print(f"[!] Error: {e}")
    sys.exit(1)

size = dest.stat().st_size
if size < 5_000_000:
    print(f"[!] Archivo muy pequeño ({size} bytes), no es valido")
    sys.exit(1)

print(f"[OK] Descargado: {size / 1_048_576:.1f} MB")
print(f"[OK] Ruta: {dest}")