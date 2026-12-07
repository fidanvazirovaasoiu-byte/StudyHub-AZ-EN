"""Settings for the hosted university demonstration."""
import json
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from .settings import *  # noqa: F403

DATA_DIR = Path.home() / ".studyhub"
try:
    host_config = json.loads((DATA_DIR / "config.json").read_text())
    SECRET_KEY = host_config["secret_key"]
    HOSTNAME = host_config["hostname"]
except (OSError, ValueError, KeyError) as error:
    raise ImproperlyConfigured("Run deployment/prepare-pythonanywhere.sh first.") from error

DEBUG = False
ALLOWED_HOSTS = [HOSTNAME]
CSRF_TRUSTED_ORIGINS = [f"https://{HOSTNAME}"]
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": DATA_DIR / "db.sqlite3",
    },
}
MEDIA_ROOT = DATA_DIR / "media"
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
# PythonAnywhere handles redirects at the HTTPS edge.
SECURE_SSL_REDIRECT = False
SECURE_HSTS_SECONDS = 86400
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False
