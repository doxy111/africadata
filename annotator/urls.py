from django.urls import path
from . import views

urlpatterns = [
    path("", views.home),
    path("signup/", views.signup_view),
    path("login/", views.login_view),
    path("logout/", views.logout_view),
    path("dashboard/", views.dashboard),
    path("leaderboard/", views.leaderboard),

    # 🔥 NEW
    path("submit-ajax/", views.submit_task_ajax),
]