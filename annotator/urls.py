from django.urls import path
from . import views

urlpatterns = [
    path('', views.home),
    path('signup/', views.signup_view),
    path('login/', views.login_view),
    path('logout/', views.logout_view),
    path('work/', views.work),
    path('export/', views.export_data),
    path('upload/', views.upload_tasks),
    path('leaderboard/', views.leaderboard),
]