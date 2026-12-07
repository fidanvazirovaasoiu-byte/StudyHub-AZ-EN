from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from .forms import RegistrationForm, MaterialForm, ProfileForm
from .models import Material, MaterialRating, MaterialVote, Quiz, QuizAttempt, QuizAnswer, Profile, Subject, University, Category
from .translations import TRANSLATIONS

def tr(request, key, fallback=None):
    language = request.session.get("ui_language", "en")
    return TRANSLATIONS.get(language, TRANSLATIONS["en"]).get(key, fallback or key)

def home(request):
    featured = Material.objects.filter(status="approved").select_related("subject", "university", "author")[:6]
    return render(request, "learning/home.html", {"featured": featured, "subjects": Subject.objects.all()[:8], "universities": University.objects.all()[:6], "quiz_count": Quiz.objects.filter(is_active=True).count()})

def switch_language(request):
    if request.method == "POST":
        lang = request.POST.get("language", "en")
        if lang in ("en", "az"): request.session["ui_language"] = lang
    target = request.POST.get("next", "")
    if target and url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return redirect(target)
    return redirect("home")

def register(request):
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        request.session["ui_language"] = user.profile.preferred_language
        login(request, user)
        messages.success(request, tr(request, "account_ready"))
        return redirect("dashboard")
    return render(request, "registration/register.html", {"form": form})

@login_required
def dashboard(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    context = {"profile": profile, "materials": Material.objects.filter(author=request.user).order_by("-created_at")[:4], "attempts": request.user.quiz_attempts.select_related("quiz")[:5], "quizzes": Quiz.objects.filter(is_active=True)[:4]}
    return render(request, "learning/dashboard.html", context)

@login_required
def profile(request):
    form = ProfileForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        request.session["ui_language"] = form.cleaned_data["preferred_language"]
        messages.success(request, tr(request, "profile_updated", "Your profile has been updated."))
        return redirect("profile")
    return render(request, "learning/profile.html", {"form": form})

def material_list(request):
    qs = Material.objects.filter(status="approved").select_related("subject", "university", "category", "author")
    query = request.GET.get("q", "").strip()
    if query: qs = qs.filter(Q(title__icontains=query) | Q(description__icontains=query) | Q(content__icontains=query) | Q(subject__name__icontains=query))
    for key, field in (("university", "university__slug"), ("subject", "subject__slug"), ("category", "category__slug"), ("language", "language")):
        value = request.GET.get(key)
        if value: qs = qs.filter(**{field: value})
    return render(request, "learning/material_list.html", {"materials": qs, "query": query, "universities": University.objects.all(), "subjects": Subject.objects.all(), "categories": Category.objects.all()})

@login_required
def material_upload(request):
    form = MaterialForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        material = form.save(commit=False)
        material.author = request.user
        material.status = "pending"
        material.save()
        messages.success(request, tr(request, "admin_review"))
        return redirect("material_detail", pk=material.pk)
    return render(request, "learning/material_form.html", {"form": form})

def material_detail(request, pk):
    material = get_object_or_404(Material.objects.select_related("university", "subject", "category", "author"), pk=pk)
    if material.status != "approved" and not (request.user.is_authenticated and (request.user == material.author or request.user.is_staff)): raise Http404
    related = Material.objects.filter(status="approved", subject=material.subject).exclude(pk=pk)[:3]
    rating = material.ratings.filter(user=request.user).first() if request.user.is_authenticated else None
    vote = material.votes.filter(user=request.user).first() if request.user.is_authenticated else None
    return render(request, "learning/material_detail.html", {"material": material, "related": related, "user_rating": rating, "user_vote": vote})

def material_download(request, pk):
    material = get_object_or_404(Material, pk=pk)
    if material.status != "approved" and not (request.user.is_authenticated and (request.user == material.author or request.user.is_staff)):
        raise Http404
    if not material.file:
        raise Http404
    try:
        stream = material.file.open("rb")
    except FileNotFoundError as error:
        raise Http404 from error
    return FileResponse(stream, as_attachment=True, filename=material.file.name.rsplit("/", 1)[-1])

@login_required
@require_POST
def material_rate(request, pk):
    material = get_object_or_404(Material, pk=pk, status="approved")
    try: score = int(request.POST.get("score", ""))
    except ValueError: score = 0
    if score not in range(1, 6): messages.error(request, tr(request, "rating_validation", "Choose a rating from 1 to 5."))
    else:
        _, created = MaterialRating.objects.get_or_create(
            material=material, user=request.user, defaults={"score": score},
        )
        if created:
            messages.success(request, tr(request, "rating_thanks", "Thanks for rating this material."))
        else:
            messages.info(request, tr(request, "already_rated", "You have already rated this material."))
    return redirect("material_detail", pk=pk)

@login_required
@require_POST
def material_vote(request, pk):
    material = get_object_or_404(Material, pk=pk, status="approved")
    _, created = MaterialVote.objects.get_or_create(material=material, user=request.user, defaults={"useful": True})
    messages.success(request, tr(request, "vote_thanks", "Thanks — your vote is recorded.") if created else tr(request, "already_voted", "Your vote has already been recorded."))
    return redirect("material_detail", pk=pk)

def quiz_list(request):
    return render(request, "learning/quiz_list.html", {"quizzes": Quiz.objects.filter(is_active=True).select_related("subject")})

@login_required
def quiz_detail(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk, is_active=True)
    questions = list(quiz.questions.prefetch_related("options"))
    if request.method == "POST":
        if not questions:
            messages.error(request, tr(request, "no_questions", "This quiz has no questions yet."))
            return redirect("quiz_detail", pk=pk)
        with transaction.atomic():
            attempt = QuizAttempt.objects.create(quiz=quiz, user=request.user, total_questions=len(questions))
            correct = 0
            for question in questions:
                raw = request.POST.get(f"question_{question.pk}", "")
                option = next((option for option in question.options.all() if str(option.pk) == raw), None)
                is_correct = bool(option and option.is_correct)
                correct += int(is_correct)
                QuizAnswer.objects.create(attempt=attempt, question=question, selected_option=option, is_correct=is_correct)
            attempt.score = correct
            attempt.save(update_fields=["score", "updated_at"])
        return redirect("attempt_detail", pk=attempt.pk)
    return render(request, "learning/quiz_detail.html", {"quiz": quiz, "questions": questions})

@login_required
def attempt_detail(request, pk):
    attempt = get_object_or_404(QuizAttempt.objects.select_related("quiz").prefetch_related("answers__question__options"), pk=pk, user=request.user)
    return render(request, "learning/attempt_detail.html", {"attempt": attempt})

def about(request): return render(request, "learning/about.html")


@login_required
def quiz_create(request):
    from .forms import QuizCreationForm, QuizQuestionFormSet
    from .models import Question, AnswerOption
    data = request.POST if request.method == 'POST' else None
    form = QuizCreationForm(data)
    questions = QuizQuestionFormSet(data, prefix='questions')
    if request.method == 'POST' and form.is_valid() and questions.is_valid():
        with transaction.atomic():
            quiz = form.save(commit=False)
            quiz.creator = request.user
            quiz.is_active = False  # staff review before publication
            quiz.save()
            for order, row in enumerate((q.cleaned_data for q in questions if q.cleaned_data), 1):
                question = Question.objects.create(quiz=quiz, text=row['text'], explanation=row['explanation'], order=order)
                for i in range(1, 5):
                    AnswerOption.objects.create(question=question, text=row[f'option_{i}'], order=i, is_correct=str(i)==row['correct'])
        messages.success(request, 'Quiz submitted for staff review.' if request.session.get('ui_language') != 'az' else 'Test yoxlanış üçün göndərildi.')
        return redirect('quiz_list')
    return render(request, 'learning/quiz_create.html', {'form': form, 'questions': questions})
