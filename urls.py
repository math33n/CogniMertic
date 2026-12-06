from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("api/health/", views.api_health, name="api_health"),
    path("api/questions/", views.api_questions, name="api_questions"),
    path("api/submit/", views.api_submit, name="api_submit"),
    path("api/leaderboard/", views.api_leaderboard, name="api_leaderboard"),
]
