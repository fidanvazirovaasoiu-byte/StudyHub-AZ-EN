"""Import the reviewed December snapshot. Never execute supplied SQL."""
import hashlib
import sqlite3
from contextlib import closing
from pathlib import Path

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Q
from django.utils.text import slugify

from learning.models import (
    AnswerOption, Category, Material, Offering, Question, Quiz, Subject, University,
)

DIGEST = "36a80662957ebe8b0312212880a066dc8af89ee3425558003cfad5a435cb4d5f"
ARCH = "Azerbaijan University of Architecture and Construction"
MODELS = (User, University, Subject, Offering, Category, Material, Quiz, Question, AnswerOption)


def counts():
    return {model.__name__: model.objects.count() for model in MODELS}


def resolve(model, name, slug, **extra):
    match = Q(name__iexact=name) | Q(slug__iexact=slug)
    if model == University:
        match |= Q(short_name__iexact=extra["short_name"])
    rows = list(model.objects.filter(match))
    if not rows:
        return model.objects.create(name=name, slug=slug, **extra)
    if len(rows) != 1 or rows[0].name.casefold() != name.casefold():
        raise CommandError(f"Ambiguous catalogue entry: {name}. Review aliases first.")
    return rows[0]


def catalogue(db):
    universities = {}
    for row in db.execute("SELECT * FROM university ORDER BY id"):
        name = row["name_en"].removesuffix(" (UNEC)")
        code = "AzUAC" if name == ARCH else row["code"]
        universities[row["id"]] = (
            resolve(University, name, slugify(code), short_name=code, city=row["city"]), row
        )
    links = {}
    for row in db.execute("SELECT * FROM subject ORDER BY id"):
        uni, source = universities[row["university_id"]]
        subject = resolve(Subject, row["name_en"], row["slug"])
        labels = dict(university_az=source["name_az"], subject_az=row["name_az"],
                      source_code=source["code"])
        link, _ = Offering.objects.get_or_create(university=uni, subject=subject, defaults=labels)
        if any(getattr(link, k) != v for k, v in labels.items()):
            raise CommandError(f"Conflicting offering: {link}")
        links[row["id"]] = dict(university=uni, subject=subject)
    return links


def bilingual(row, field="text"):
    return f"{row[field + '_az']} / {row[field + '_en']}"


class Command(BaseCommand):
    help = "Preview the reviewed StudyHub SQLite snapshot. Only --apply commits."

    def add_arguments(self, parser):
        parser.add_argument("source", type=Path)
        mode = parser.add_mutually_exclusive_group()
        mode.add_argument("--apply", action="store_true")
        mode.add_argument("--dry-run", action="store_true")

    def handle(self, source, apply, **options):
        try:
            data = source.read_bytes()
        except OSError as error:
            raise CommandError(str(error)) from error
        if hashlib.sha256(data).hexdigest() != DIGEST:
            raise CommandError("Unreviewed snapshot. Check the file and mapping before import.")
        with closing(sqlite3.connect(":memory:")) as db:
            db.deserialize(data)
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA query_only=ON")
            if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok" or list(
                db.execute("PRAGMA foreign_key_check")
            ):
                raise CommandError("Source integrity failure")
            with transaction.atomic():
                before = counts()
                self.load(db)
                after = counts()
                if not apply:
                    transaction.set_rollback(True)
        self.stdout.write(f"Before {before}")
        self.stdout.write(f"{'Committed' if apply else 'Projected (rolled back)'} {after}")

    def load(self, db):
        links = catalogue(db)
        category = resolve(Category, "Concept summary", "concept-summary")
        author, created = User.objects.get_or_create(
            username="studyhub_snapshot", defaults={"is_active": False}
        )
        if created:
            author.set_unusable_password()
            author.save(update_fields=["password"])
        elif author.is_active or author.is_staff or author.is_superuser or author.has_usable_password():
            raise CommandError("Reserved demo contributor conflicts with an existing account.")

        for row in db.execute("SELECT * FROM study_material ORDER BY id"):
            key = f"dec26:material:{row['id']}"
            if Material.objects.filter(import_key=key).exists():
                continue
            scope = dict(**links[row["subject_id"]], language=row["language"])
            if Material.objects.filter(**scope, title__iexact=row["title"]).exists():
                self.stderr.write(f"Review existing title, skipped {key}")
                continue
            note = (f"Demo · {row['source_url']} · {row['license']} · "
                    f"Source flag: {row['source_verified']} · uploader #{row['uploader_id']}")
            material = Material(
                **scope, import_key=key, title=row["title"], description=row["summary"],
                content=row["summary"], source_note=note, author=author, category=category,
                status="pending", is_demo=True,
            )
            material.full_clean()
            material.save()

        for row in db.execute("SELECT * FROM quiz ORDER BY id"):
            key = f"dec26:quiz:{row['id']}"
            if Quiz.objects.filter(import_key=key).exists():
                continue
            scope = links[row["subject_id"]]
            titles = Q(title__iexact=bilingual(row, "title"))
            for lang in ("az", "en"):
                titles |= Q(title__iexact=row["title_" + lang])
            if Quiz.objects.filter(
                titles, Q(university=scope["university"]) | Q(university=None),
                subject=scope["subject"],
            ).exists():
                self.stderr.write(f"Review existing title, skipped {key}")
                continue
            quiz = Quiz(
                **scope, import_key=key, title=bilingual(row, "title"), language="bi",
                description=f"Demo · {scope['university']} · Practice only / Nümunə · "
                            f"Source creator #{row['creator_id']}",
                is_active=False, is_demo=True, creator=author,
            )
            quiz.full_clean()
            quiz.save()
            questions = db.execute("SELECT * FROM question WHERE quiz_id=? ORDER BY id", (row["id"],))
            for i, q in enumerate(questions, 1):
                question = Question.objects.create(quiz=quiz, text=bilingual(q), order=i)
                answers = list(db.execute(
                    "SELECT * FROM answer WHERE question_id=? ORDER BY id", (q["id"],)
                ))
                if len(answers) != 4 or sum(a["is_correct"] for a in answers) != 1:
                    raise CommandError(f"Invalid question {q['id']}")
                for j, answer in enumerate(answers, 1):
                    option = AnswerOption(question=question, text=bilingual(answer),
                                          is_correct=bool(answer["is_correct"]), order=j)
                    option.full_clean()
                    option.save()
