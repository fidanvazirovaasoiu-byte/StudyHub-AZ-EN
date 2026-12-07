#!/bin/sh
set -eu
umask 077
cd "$(dirname "$0")/.."
if [ "$#" -ne 1 ]; then
    printf 'Usage: %s HOSTNAME\n' "$0" >&2
    exit 2
fi
project_dir="$(pwd)"
python3.12 -m venv "$HOME/.studyhub-venv"
python="$HOME/.studyhub-venv/bin/python"
"$python" -m pip install --no-cache-dir -r requirements.txt
"$python" - "$1" "$project_dir" <<'PY'
import json
import re
import secrets
import sys
from pathlib import Path

hostname, project = sys.argv[1:]
if not re.fullmatch(r"[a-z0-9]+\.(?:eu\.)?pythonanywhere\.com", hostname):
    raise SystemExit("Enter the complete PythonAnywhere hostname without https://.")
root = Path.home() / ".studyhub"
root.mkdir(mode=0o700, exist_ok=True)
(root / "media").mkdir(mode=0o700, exist_ok=True)
config = root / "config.json"
if config.exists():
    if json.loads(config.read_text())["hostname"] != hostname:
        raise SystemExit("Stored hostname differs. Check the target before changing the configuration.")
else:
    with config.open("x") as handle:
        json.dump({"hostname": hostname, "secret_key": secrets.token_urlsafe(64)}, handle)
(root / "wsgi.py").write_text(
    "import os\nimport sys\n"
    f"sys.path.insert(0, {project!r})\n"
    "os.environ['DJANGO_SETTINGS_MODULE'] = 'config.pythonanywhere'\n"
    "from django.core.wsgi import get_wsgi_application\n"
    "application = get_wsgi_application()\n"
)
PY
export DJANGO_SETTINGS_MODULE=config.pythonanywhere
"$python" manage.py migrate --noinput
"$python" manage.py seed_demo
"$python" manage.py collectstatic --noinput
"$python" manage.py check
printf 'Virtualenv: %s\nWSGI template: %s\nStatic directory: %s\n' \
    "$HOME/.studyhub-venv" "$HOME/.studyhub/wsgi.py" "$project_dir/staticfiles"
