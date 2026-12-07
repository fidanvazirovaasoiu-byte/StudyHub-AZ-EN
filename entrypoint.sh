#!/bin/sh
set -eu
mkdir -p /app/data /app/media
export DJANGO_DB_PATH="${DJANGO_DB_PATH:-/app/data/db.sqlite3}"
python manage.py migrate --noinput
python manage.py seed_demo
if [ -n "${DJANGO_SUPERUSER_USERNAME:-}" ] && [ -n "${DJANGO_SUPERUSER_PASSWORD:-}" ]; then
  python manage.py shell -c 'import os; from django.contrib.auth import get_user_model; U=get_user_model(); username=os.environ["DJANGO_SUPERUSER_USERNAME"]; U.objects.filter(username=username).exists() or U.objects.create_superuser(username, os.environ.get("DJANGO_SUPERUSER_EMAIL", ""), os.environ["DJANGO_SUPERUSER_PASSWORD"])'
fi
exec python manage.py runserver 0.0.0.0:8000
