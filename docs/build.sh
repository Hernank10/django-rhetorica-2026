#!/usr/bin/env bash
set -o errexit

echo "=== BUILD START ==="
pip install -r requirements.txt
python manage.py collectstatic --noinput
echo "=== BUILD DONE ==="