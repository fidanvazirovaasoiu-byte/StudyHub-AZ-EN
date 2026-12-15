from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils.text import slugify

class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta: abstract = True

class University(TimeStampedModel):
    name = models.CharField(max_length=180, unique=True)
    short_name = models.CharField(max_length=30, blank=True)
    city = models.CharField(max_length=80, default="Baku")
    slug = models.SlugField(unique=True, blank=True)
    def save(self, *args, **kwargs):
        self.slug = self.slug or slugify(self.short_name or self.name)
        super().save(*args, **kwargs)
    def __str__(self): return self.short_name or self.name

class Profile(TimeStampedModel):
    LANGUAGES = [("az", "Azərbaycan dili"), ("en", "English")]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    university = models.ForeignKey(University, null=True, blank=True, on_delete=models.SET_NULL, related_name="students")
    preferred_language = models.CharField(max_length=2, choices=LANGUAGES, default="en")
    bio = models.CharField(max_length=240, blank=True)
    def __str__(self): return f"Profile: {self.user.username}"

class Subject(TimeStampedModel):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    description = models.CharField(max_length=240, blank=True)
    def save(self, *args, **kwargs):
        self.slug = self.slug or slugify(self.name)
        super().save(*args, **kwargs)
    def __str__(self): return self.name

class Category(TimeStampedModel):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    def save(self, *args, **kwargs):
        self.slug = self.slug or slugify(self.name)
        super().save(*args, **kwargs)
    def __str__(self): return self.name

class Material(TimeStampedModel):
    import_key = models.CharField(max_length=64, unique=True, null=True, editable=False)
    LANGUAGES = [("az", "Azərbaycan dili"), ("en", "English")]
    STATUSES = [("pending", "Pending review"), ("approved", "Approved"), ("rejected", "Rejected")]
    PAPER_TYPES = [("not_exam", "Study material"), ("sample", "Sample practice paper"), ("official", "Official university paper")]
    title = models.CharField(max_length=220)
    description = models.TextField()
    content = models.TextField(blank=True, help_text="Markdown notes are supported. Scripts and unsafe links are removed when displayed.")
    university = models.ForeignKey(University, on_delete=models.PROTECT, related_name="materials")
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name="materials")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="materials")
    language = models.CharField(max_length=2, choices=LANGUAGES)
    paper_type = models.CharField(max_length=10, choices=PAPER_TYPES, default="not_exam")
    source_note = models.CharField(max_length=300, blank=True, help_text="State whether the paper is original, openly licensed, or institutionally issued.")
    file = models.FileField(upload_to="materials/%Y/%m/", blank=True, null=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="materials")
    status = models.CharField(max_length=10, choices=STATUSES, default="pending")
    is_demo = models.BooleanField(default=False, help_text="Identifies illustrative demonstration content.")
    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status", "language"]), models.Index(fields=["category", "paper_type"])]
    def __str__(self): return self.title
    @property
    def average_rating(self):
        result = self.ratings.aggregate(avg=models.Avg("score"))["avg"]
        return round(result, 1) if result is not None else None
    @property
    def vote_count(self): return self.votes.filter(useful=True).count()

class MaterialRating(TimeStampedModel):
    material = models.ForeignKey(Material, on_delete=models.CASCADE, related_name="ratings")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="material_ratings")
    score = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    class Meta:
        constraints = [models.UniqueConstraint(fields=["material", "user"], name="unique_material_rating_per_user"), models.CheckConstraint(condition=models.Q(score__gte=1, score__lte=5), name="rating_score_1_to_5")]
    def __str__(self): return f"{self.material} — {self.score}/5"

class MaterialVote(TimeStampedModel):
    material = models.ForeignKey(Material, on_delete=models.CASCADE, related_name="votes")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="material_votes")
    useful = models.BooleanField(default=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["material", "user"], name="unique_material_vote_per_user")]

class Quiz(TimeStampedModel):
    import_key = models.CharField(max_length=64, unique=True, null=True, editable=False)
    university = models.ForeignKey(University, null=True, blank=True, on_delete=models.SET_NULL)
    creator = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="created_quizzes")
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    subject = models.ForeignKey(Subject, null=True, blank=True, on_delete=models.SET_NULL, related_name="quizzes")
    language = models.CharField(max_length=2, choices=Material.LANGUAGES + [("bi", "AZ / EN")], default="en")
    is_active = models.BooleanField(default=True)
    is_demo = models.BooleanField(default=False)
    def __str__(self): return self.title
    @property
    def question_count(self): return self.questions.count()

class Question(TimeStampedModel):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    text = models.TextField()
    explanation = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=1)
    class Meta:
        ordering = ["order", "id"]
        constraints = [models.UniqueConstraint(fields=["quiz", "order"], name="unique_question_order_per_quiz")]
    def __str__(self): return f"{self.quiz}: Q{self.order}"

class AnswerOption(TimeStampedModel):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="options")
    text = models.CharField(max_length=400)
    is_correct = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=1)
    class Meta:
        ordering = ["order", "id"]
        constraints = [models.UniqueConstraint(fields=["question", "order"], name="unique_option_order_per_question")]
    def __str__(self): return self.text

class QuizAttempt(TimeStampedModel):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="attempts")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="quiz_attempts")
    score = models.PositiveIntegerField(default=0)
    total_questions = models.PositiveIntegerField(default=0)
    class Meta: ordering = ["-created_at"]
    @property
    def percentage(self): return round(100 * self.score / self.total_questions) if self.total_questions else 0
    def __str__(self): return f"{self.user} — {self.quiz} ({self.score}/{self.total_questions})"

class QuizAnswer(models.Model):
    attempt = models.ForeignKey(QuizAttempt, on_delete=models.CASCADE, related_name="answers")
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_option = models.ForeignKey(AnswerOption, null=True, blank=True, on_delete=models.SET_NULL)
    is_correct = models.BooleanField(default=False)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["attempt", "question"], name="unique_question_per_attempt")]


class Offering(models.Model):
    """Optional catalogue links, including subjects without any resources yet."""
    university = models.ForeignKey(University, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    university_az = models.CharField(max_length=180)
    subject_az = models.CharField(max_length=120)
    source_code = models.CharField(max_length=30)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["university", "subject"], name="unique_offering")
        ]

    def __str__(self):
        return f"{self.university} · {self.subject}"
