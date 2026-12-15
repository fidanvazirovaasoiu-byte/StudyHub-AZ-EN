from django.contrib import admin
from .models import Offering, University, Profile, Subject, Category, Material, MaterialRating, MaterialVote, Quiz, Question, AnswerOption, QuizAttempt, QuizAnswer

@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ("name", "short_name", "city")
    search_fields = ("name", "short_name", "city")

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "university", "preferred_language")
    search_fields = ("user__username", "user__email")
    list_filter = ("university", "preferred_language")

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin): search_fields = ("name",)
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin): search_fields = ("name",)

@admin.action(description="Approve selected materials")
def approve_materials(modeladmin, request, queryset): queryset.update(status="approved")
@admin.action(description="Reject selected materials")
def reject_materials(modeladmin, request, queryset): queryset.update(status="rejected")

@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ("title", "university", "subject", "language", "paper_type", "status", "author", "created_at", "is_demo")
    list_filter = ("university", "subject", "language", "status", "category", "paper_type", "is_demo")
    search_fields = ("title", "description", "content", "author__username")
    readonly_fields = ("created_at", "updated_at")
    actions = (approve_materials, reject_materials)

@admin.register(MaterialRating)
class MaterialRatingAdmin(admin.ModelAdmin):
    list_display = ("material", "user", "score", "created_at")
    list_filter = ("score",)
    search_fields = ("material__title", "user__username")
@admin.register(MaterialVote)
class MaterialVoteAdmin(admin.ModelAdmin):
    list_display = ("material", "user", "useful", "created_at")
    search_fields = ("material__title", "user__username")

class AnswerOptionInline(admin.TabularInline):
    model = AnswerOption
    extra = 4
class QuestionInline(admin.StackedInline):
    model = Question
    extra = 1
    show_change_link = True
@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ("title", "creator", "university", "subject", "language", "is_active", "is_demo")
    list_filter = ("is_active", "language", "is_demo")
    search_fields = ("title", "description")
    inlines = (QuestionInline,)
@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("quiz", "order", "text")
    list_filter = ("quiz",)
    inlines = (AnswerOptionInline,)
@admin.register(AnswerOption)
class AnswerOptionAdmin(admin.ModelAdmin):
    list_display = ("question", "order", "text", "is_correct")
    list_filter = ("is_correct",)
@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ("user", "quiz", "score", "total_questions", "created_at")
    list_filter = ("quiz",)
    search_fields = ("user__username", "quiz__title")
@admin.register(QuizAnswer)
class QuizAnswerAdmin(admin.ModelAdmin):
    list_display = ("attempt", "question", "selected_option", "is_correct")


@admin.register(Offering)
class OfferingAdmin(admin.ModelAdmin):
    list_display = ("university", "subject", "subject_az", "university_az", "source_code")
    list_filter = ("university", "subject")
    search_fields = ("subject__name", "subject_az", "university__name", "university_az")
