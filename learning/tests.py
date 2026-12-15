from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
import tempfile
from .models import University, Subject, Category, Material, MaterialRating, MaterialVote, Quiz, Question, AnswerOption, QuizAttempt

class PlatformTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.test_media = tempfile.TemporaryDirectory(prefix="studyhub-test-media-")
        cls.media_override = override_settings(MEDIA_ROOT=cls.test_media.name)
        cls.media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls.media_override.disable()
        cls.test_media.cleanup()

    @classmethod
    def setUpTestData(cls):
        cls.uni = University.objects.create(name="Azerbaijan State Oil and Industry University", short_name="ASOIU")
        cls.subject = Subject.objects.create(name="Computer Science")
        cls.category = Category.objects.create(name="Lecture notes")
        cls.user = User.objects.create_user(username="learner", password="StudyPass123!", email="student@example.com")
        cls.other = User.objects.create_user(username="other", password="StudyPass123!")
        cls.material = Material.objects.create(title="Algorithms overview", description="A concise demo note.", university=cls.uni, subject=cls.subject, category=cls.category, language="en", author=cls.user, status="approved", is_demo=True)
        cls.pending = Material.objects.create(title="Pending note", description="Awaiting review.", university=cls.uni, subject=cls.subject, category=cls.category, language="az", author=cls.user, status="pending")
        cls.quiz = Quiz.objects.create(title="Intro quiz", subject=cls.subject, is_demo=True)
        q = Question.objects.create(quiz=cls.quiz, text="2 + 2 = ?", order=1)
        cls.correct = AnswerOption.objects.create(question=q, text="4", is_correct=True, order=1)
        AnswerOption.objects.create(question=q, text="5", order=2)

    def test_home_and_material_search_filters(self):
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)
        response = self.client.get(reverse("material_list"), {"q":"algorithm", "university":self.uni.slug, "language":"en"})
        self.assertContains(response, "Algorithms overview")
        self.assertNotContains(response, "Pending note")

    def test_registration_login_logout_dashboard(self):
        response = self.client.post(reverse("register"), {"username":"newstudent", "email":"new@example.com", "password1":"ValidPass!912", "password2":"ValidPass!912", "university":self.uni.pk, "preferred_language":"az"})
        self.assertRedirects(response, reverse("dashboard"))
        self.assertTrue(User.objects.filter(username="newstudent").exists())
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)
        profile_response = self.client.post(reverse("profile"), {"first_name":"New", "last_name":"Learner", "email":"updated@example.com", "university":self.uni.pk, "preferred_language":"en", "bio":"Computer science student"})
        self.assertRedirects(profile_response, reverse("profile"))
        self.assertEqual(User.objects.get(username="newstudent").profile.bio, "Computer science student")
        self.client.logout()
        self.assertRedirects(self.client.get(reverse("dashboard")), f"{reverse('login')}?next={reverse('dashboard')}")
        self.assertEqual(self.client.post(reverse("login"), {"username":"learner", "password":"StudyPass123!"}).status_code, 302)
        self.assertEqual(self.client.post(reverse("logout")).status_code, 302)

    def test_material_submission_pending_and_safe_file_validation(self):
        self.client.force_login(self.user)
        payload = {"title":"Student upload", "description":"A test submission", "content":"Some notes", "university":self.uni.pk, "subject":self.subject.pk, "category":self.category.pk, "language":"en"}
        response = self.client.post(reverse("material_upload"), {**payload, "file":SimpleUploadedFile("malware.exe", b"x")})
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context["form"], "file", "Upload a PDF, DOCX or PPTX document only.")
        response = self.client.post(reverse("material_upload"), {**payload, "file":SimpleUploadedFile("fake.pdf", b"not a pdf")})
        self.assertFormError(response.context["form"], "file", "The file content does not look like a PDF document.")
        response = self.client.post(reverse("material_upload"), {**payload, "file":SimpleUploadedFile("fake.docx", b"PK but not a zip")})
        self.assertFormError(response.context["form"], "file", "The file is not a valid DOCX/PPTX package.")
        response = self.client.post(reverse("material_upload"), {**payload, "file":SimpleUploadedFile("large.pdf", b"%PDF-" + b"x" * (10 * 1024 * 1024))})
        self.assertFormError(response.context["form"], "file", "The maximum file size is 10 MB.")
        response = self.client.post(reverse("material_upload"), {**payload, "file":SimpleUploadedFile("notes.pdf", b"%PDF-demo")})
        self.assertEqual(response.status_code, 302)
        pending_upload = Material.objects.get(title="Student upload")
        self.assertEqual(pending_upload.status, "pending")
        download = self.client.get(reverse("material_download", args=[pending_upload.pk]))
        try:
            self.assertEqual(download.status_code, 200)
            self.assertEqual(b"".join(download.streaming_content), b"%PDF-demo")
        finally:
            download.close()
        self.assertEqual(self.client.get(reverse("material_detail", args=[self.pending.pk])).status_code, 200)
        self.client.logout()
        self.assertEqual(self.client.get(reverse("material_detail", args=[self.pending.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("material_download", args=[pending_upload.pk])).status_code, 404)

    def test_admin_approval_and_admin_access(self):
        self.assertEqual(self.client.get("/admin/").status_code, 302)
        staff = User.objects.create_superuser(username="admin", email="admin@example.com", password="AdminPass123!")
        self.client.force_login(staff)
        response = self.client.post("/admin/learning/material/", {"action":"approve_materials", "_selected_action":[self.pending.pk], "index":0})
        self.assertEqual(response.status_code, 302)
        self.pending.refresh_from_db()
        self.assertEqual(self.pending.status, "approved")

    def test_rating_vote_uniqueness_and_auth(self):
        self.assertEqual(self.client.post(reverse("material_rate", args=[self.material.pk]), {"score":5}).status_code, 302)
        self.client.force_login(self.user)
        url = reverse("material_rate", args=[self.material.pk])
        self.client.post(url, {"score":"5"})
        self.client.post(url, {"score":"1"})
        self.assertEqual(MaterialRating.objects.filter(material=self.material, user=self.user).count(), 1)
        vote_url = reverse("material_vote", args=[self.material.pk])
        self.client.post(vote_url); self.client.post(vote_url)
        self.assertEqual(MaterialVote.objects.filter(material=self.material, user=self.user).count(), 1)
        self.assertEqual(self.client.post(url, {"score":"9"}).status_code, 302)

    def test_quiz_scoring_is_persisted_and_attempt_is_private(self):
        self.assertEqual(self.client.get(reverse("quiz_list")).status_code, 200)
        self.assertEqual(self.client.get(reverse("quiz_detail", args=[self.quiz.pk])).status_code, 302)
        self.client.force_login(self.user)
        q = self.quiz.questions.first()
        response = self.client.post(reverse("quiz_detail", args=[self.quiz.pk]), {f"question_{q.pk}":str(self.correct.pk)})
        self.assertEqual(response.status_code, 302)
        attempt = QuizAttempt.objects.get(user=self.user)
        self.assertEqual(attempt.score, 1)
        self.assertEqual(attempt.percentage, 100)
        self.assertEqual(self.client.get(reverse("attempt_detail", args=[attempt.pk])).status_code, 200)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse("attempt_detail", args=[attempt.pk])).status_code, 404)

    def test_language_switch_translates_shared_interface(self):
        response = self.client.post(reverse("switch_language"), {"language": "az", "next": reverse("home")})
        self.assertRedirects(response, reverse("home"))
        response = self.client.get(reverse("home"))
        self.assertContains(response, "Ana səhifə")
        self.assertContains(response, "Tədris materialları")
        self.assertContains(response, "Birlikdə daha yaxşı öyrənək.")

    def test_markdown_is_rendered_and_unsafe_markup_is_removed(self):
        self.material.content = "# Safe heading\n\n**Bold** [safe](https://example.com) <script>alert('x')</script><img src=x onerror=alert(1)>"
        self.material.save(update_fields=["content", "updated_at"])
        response = self.client.get(reverse("material_detail", args=[self.material.pk]))
        self.assertContains(response, "<h1>Safe heading</h1>", html=True)
        self.assertContains(response, "<strong>Bold</strong>", html=True)
        self.assertNotContains(response, "<script>")
        self.assertNotContains(response, "onerror")

    def test_sample_exam_paper_is_explicitly_distinguished(self):
        category = Category.objects.create(name="Past exams & practice papers")
        paper = Material.objects.create(title="Sample paper", description="Practice", content="# Sample", university=self.uni, subject=self.subject, category=category, language="en", paper_type="sample", source_note="Original", author=self.user, status="approved")
        response = self.client.get(reverse("material_detail", args=[paper.pk]))
        self.assertContains(response, "Sample practice paper")
        self.assertContains(response, "not an official university paper")

    def test_download_with_missing_attachment_returns_404(self):
        self.material.file.name = "materials/missing.pdf"
        self.material.save(update_fields=["file"])
        self.assertEqual(
            self.client.get(reverse("material_download", args=[self.material.pk])).status_code,
            404,
        )

    def test_quiz_ignores_unrecognized_option_identifier(self):
        self.client.force_login(self.user)
        question = self.quiz.questions.get()
        response = self.client.post(
            reverse("quiz_detail", args=[self.quiz.pk]),
            {f"question_{question.pk}": "9" * 5000},
        )
        attempt = QuizAttempt.objects.get(user=self.user)
        self.assertRedirects(response, reverse("attempt_detail", args=[attempt.pk]))
        self.assertEqual(attempt.score, 0)
        self.assertIsNone(attempt.answers.get().selected_option)


from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

class StudentQuizCreationTests(TestCase):
    def test_student_can_submit_inactive_quiz(self):
        from .models import Quiz
        user = get_user_model().objects.create_user(username='quiz_author', password='Example-test-only-123')
        self.client.force_login(user)
        data = {'title':'Student quiz','description':'Practice','language':'en','questions-TOTAL_FORMS':'4','questions-INITIAL_FORMS':'0','questions-MIN_NUM_FORMS':'1','questions-MAX_NUM_FORMS':'10','questions-0-text':'2+2?','questions-0-option_1':'4','questions-0-option_2':'3','questions-0-option_3':'2','questions-0-option_4':'1','questions-0-correct':'1','questions-0-explanation':'Addition'}
        response = self.client.post(reverse('quiz_create'), data)
        self.assertRedirects(response, reverse('quiz_list'))
        quiz = Quiz.objects.get(title='Student quiz')
        self.assertEqual(quiz.creator, user)
        self.assertFalse(quiz.is_active)
        self.assertEqual(quiz.questions.get().options.filter(is_correct=True).count(), 1)
        reviewer = get_user_model().objects.create_superuser('reviewer', password=None)
        self.assertEqual(self.client.get(f'/quizzes/{quiz.pk}/').status_code, 404)
        self.assertEqual(self.client.get('/admin/learning/quiz/').status_code, 302)
        self.client.force_login(reviewer)
        path = f'/admin/learning/quiz/{quiz.pk}/change/'
        q = quiz.questions.get()
        response = self.client.post(path, {
            'title': quiz.title, 'language': 'en', 'creator': user.pk, 'is_active': 'on',
            'questions-TOTAL_FORMS': 1, 'questions-INITIAL_FORMS': 1,
            'questions-0-id': q.pk, 'questions-0-quiz': quiz.pk,
            'questions-0-text': q.text, 'questions-0-order': 1, '_save': 'Save',
        })
        self.assertEqual(response.status_code, 302)
        self.client.force_login(user)
        self.assertContains(self.client.get(f'/quizzes/{quiz.pk}/'), q.text)
        result = self.client.post(f'/quizzes/{quiz.pk}/', {
            f'question_{q.pk}': q.options.get(is_correct=True).pk,
        })
        attempt = user.quiz_attempts.get()
        self.assertRedirects(result, f'/attempts/{attempt.pk}/')
        self.assertEqual(attempt.percentage, 100)
        self.client.force_login(reviewer)
        self.assertEqual(self.client.get(result.url).status_code, 404)

    def test_guest_cannot_create_quiz(self):
        self.assertEqual(self.client.get(reverse('quiz_create')).status_code, 302)
