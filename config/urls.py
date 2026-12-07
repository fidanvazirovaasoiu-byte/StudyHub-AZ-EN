from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from learning import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("accounts/login/", auth_views.LoginView.as_view(), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("accounts/register/", views.register, name="register"),
    path("language/", views.switch_language, name="switch_language"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("profile/", views.profile, name="profile"),
    path("materials/", views.material_list, name="material_list"),
    path("materials/upload/", views.material_upload, name="material_upload"),
    path("materials/<int:pk>/", views.material_detail, name="material_detail"),
    path("materials/<int:pk>/download/", views.material_download, name="material_download"),
    path("materials/<int:pk>/rate/", views.material_rate, name="material_rate"),
    path("materials/<int:pk>/vote/", views.material_vote, name="material_vote"),
    path("quizzes/create/", views.quiz_create, name="quiz_create"),
    path("quizzes/", views.quiz_list, name="quiz_list"),
    path("quizzes/<int:pk>/", views.quiz_detail, name="quiz_detail"),
    path("attempts/<int:pk>/", views.attempt_detail, name="attempt_detail"),
    path("about/", views.about, name="about"),
]
