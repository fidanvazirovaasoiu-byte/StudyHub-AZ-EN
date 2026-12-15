"""Build a new local classroom database. Never opens the hosted database."""
import json
import os
from pathlib import Path
import tempfile

BASE = Path(__file__).resolve().parent
if __name__ == "__main__":
    target = BASE / "db.sqlite3"
    if target.exists() or target.is_symlink():
        raise SystemExit("db.sqlite3 already exists. Use an empty project copy.")
    if os.environ.get("DJANGO_DB_PATH") or os.environ.get("DJANGO_SETTINGS_MODULE"):
        raise SystemExit("Start in a clean shell without database or settings overrides.")
    with tempfile.TemporaryDirectory(dir=BASE) as folder:
        path = Path(folder) / "local.sqlite3"
        os.environ.update(DJANGO_SETTINGS_MODULE="config.settings", DJANGO_DB_PATH=str(path))
        import django
        django.setup()
        from django.contrib.auth.models import User
        from django.core.management import call_command
        from django.db import connection, transaction
        from learning.models import (
            University, Subject, Category, Offering, Material, Quiz, Question, AnswerOption,
        )

        call_command("migrate", interactive=False, verbosity=0)
        models = (University, Subject, Offering, Category, Material, Quiz, Question, AnswerOption)
        allowed = {model._meta.label_lower: model for model in models}
        with transaction.atomic():
            owner = User.objects.create_user("classroom_demo", password=None, is_active=False)
            for item in json.loads((BASE / "demo/catalogue.json").read_text(encoding="utf-8")):
                model = allowed[item["model"]]
                fields = item["fields"]
                for field in model._meta.fields:
                    if field.is_relation and field.name in fields:
                        fields[field.attname] = fields.pop(field.name)
                if model is Material:
                    fields["author"] = owner
                if model is Quiz:
                    fields["creator"] = owner
                model.objects.create(pk=item["pk"], **fields)
            connection.check_constraints()
            if [m.objects.count() for m in models] != [7, 6, 36, 5, 28, 8, 28, 112]:
                raise ValueError("Unexpected classroom dataset")
        connection.close()
        os.link(path, target)
        print("Local classroom database created. 28 materials and 8 quizzes.")
