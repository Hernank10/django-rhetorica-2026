from pathlib import Path

p = Path(r"E:\02_proyectos\django-rhetorica\django_retorica\settings\base.py")
c = p.read_text(encoding="utf-8")

if "USE_S3" in c and "STORAGES" in c:
    print("[SKIP] STORAGES ya configurado")
    raise SystemExit(0)

BLOQUE = '''

# ============================================================
# STORAGES: filesystem local (dev) o S3/SeaweedFS/B2 (USE_S3)
# ============================================================
USE_S3 = os.getenv("USE_S3", "False").lower() in ("true", "1", "yes")

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}

if USE_S3:
    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_STORAGE_BUCKET_NAME = os.getenv("AWS_STORAGE_BUCKET_NAME")
    AWS_S3_ENDPOINT_URL = os.getenv("AWS_S3_ENDPOINT_URL")
    AWS_S3_REGION_NAME = os.getenv("AWS_S3_REGION_NAME", "us-east-1")
    AWS_S3_CUSTOM_DOMAIN = os.getenv("AWS_S3_CUSTOM_DOMAIN")

    if not AWS_STORAGE_BUCKET_NAME:
        raise ImproperlyConfigured("USE_S3=True pero falta AWS_STORAGE_BUCKET_NAME")

    STORAGES["default"] = {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "access_key": AWS_ACCESS_KEY_ID,
            "secret_key": AWS_SECRET_ACCESS_KEY,
            "bucket_name": AWS_STORAGE_BUCKET_NAME,
            "endpoint_url": AWS_S3_ENDPOINT_URL or None,
            "region_name": AWS_S3_REGION_NAME,
            "default_acl": "public-read",
            "querystring_auth": False,
            "file_overwrite": False,
            "custom_domain": AWS_S3_CUSTOM_DOMAIN or None,
        },
    }
'''

c = c.rstrip() + BLOQUE + "\n"
p.write_text(c, encoding="utf-8")
import ast
ast.parse(p.read_text(encoding="utf-8"))
print("[OK] STORAGES condicional agregado")