import os
from io import StringIO
from pathlib import Path
from unittest import skipUnless

from django.contrib.auth.models import User
from django.core.management import call_command, CommandError
from django.test import TestCase

from .models import (
    AnswerOption, Material, MaterialRating, MaterialVote, Offering, Quiz, QuizAttempt, University,
)

SOURCE = os.getenv("STUDYHUB_SOURCE")


class SnapshotGuardTests(TestCase):
    def test_unreviewed_file_rejected(self):
        with self.assertRaisesMessage(CommandError, "Unreviewed snapshot"):
            call_command("import_studyhub", __file__, "--apply")


@skipUnless(SOURCE, "Set STUDYHUB_SOURCE to the original SQLite attachment")
class SnapshotTests(TestCase):
    def load(self, mode="--apply"):
        call_command("import_studyhub", str(Path(SOURCE)), mode, stdout=StringIO())

    def test_rollback_and_rerun(self):
        self.load("--dry-run")
        self.assertFalse(User.objects.exists())
        self.assertFalse(University.objects.exists())
        self.load()
        self.load()
        self.assertEqual(Offering.objects.count(), 36)
        self.assertEqual(Material.objects.filter(status="pending").count(), 20)
        self.assertEqual(Quiz.objects.filter(is_active=False).count(), 4)
        self.assertEqual(AnswerOption.objects.count(), 64)
        self.assertEqual(AnswerOption.objects.filter(is_correct=True).count(), 16)
        self.assertFalse(User.objects.get().has_usable_password())

    def test_existing_data(self):
        call_command("seed_demo", stdout=StringIO())
        admin = User.objects.create_superuser("existing", password=None)
        original = Material.objects.first()
        MaterialRating.objects.create(material=original, user=admin, score=4)
        MaterialVote.objects.create(material=original, user=admin)
        attempt = QuizAttempt.objects.create(quiz=Quiz.objects.first(), user=admin, score=2)
        self.load()
        self.assertEqual(Material.objects.count(), 34)
        self.assertEqual(Quiz.objects.count(), 8)
        self.assertEqual(original.vote_count, 1)
        self.assertEqual(original.average_rating, 4)
        attempt.refresh_from_db()
        self.assertEqual(attempt.score, 2)
        self.assertEqual(User.objects.get(pk=admin.pk).password, admin.password)
        self.assertEqual(University.objects.get(short_name="AMU").name, "Azerbaijan Medical University")
        self.assertEqual(Quiz.objects.get(import_key="dec26:quiz:3").university.short_name, "AzUAC")

    def test_conflict_is_atomic(self):
        User.objects.create_user("studyhub_snapshot")
        with self.assertRaises(CommandError):
            self.load()
        self.assertFalse(Offering.objects.exists())
        self.assertFalse(University.objects.exists())

    def test_review_and_filters(self):
        self.load()
        m = Material.objects.get(import_key="dec26:material:1")
        self.assertEqual(self.client.get(f"/materials/{m.pk}/").status_code, 404)
        self.client.force_login(User.objects.create_superuser("reviewer", password=None))
        self.client.post("/admin/learning/material/", {
            "action": "approve_materials", "_selected_action": [m.pk], "index": 0,
        })
        self.client.logout()
        self.load()
        self.assertContains(self.client.get(f"/materials/{m.pk}/"), "CC BY-SA")
        filters = dict(q="design", university="asoiu", subject="computer-science",
                       language="en", category="concept-summary")
        self.assertContains(self.client.get("/materials/", filters), m.title)
        for key, value in dict(university="ada", subject="physics", language="az",
                               category="other", q="absent").items():
            self.assertNotContains(self.client.get("/materials/", {**filters, key: value}), m.title)
