from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import Task, Label, Profile


def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        if User.objects.filter(username=username).exists():
            return render(request, "signup.html", {"error": "Username exists"})

        user = User.objects.create_user(username=username, password=password)
        Profile.objects.create(user=user)

        return redirect("/login/")

    return render(request, "signup.html")


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect("/")
        else:
            return render(request, "login.html", {"error": "Invalid login"})

    return render(request, "login.html")


def logout_view(request):
    logout(request)
    return redirect("/login/")


@login_required
def home(request):
    task = Task.objects.first()
    return render(request, "home.html", {"task": task})


@login_required
def dashboard(request):
    profile = request.user.profile
    return render(request, "dashboard.html", {"profile": profile})


@login_required
def leaderboard(request):
    users = Profile.objects.order_by("-xp")[:10]
    return render(request, "leaderboard.html", {"users": users})


# 🔥 AUTO TASK SYSTEM
@csrf_exempt
def submit_task_ajax(request):
    if request.method == "POST":
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Login required"})

        task_id = request.POST.get("task_id")
        answer = request.POST.get("answer")

        try:
            task = Task.objects.get(id=task_id)
        except Task.DoesNotExist:
            return JsonResponse({"error": "Task not found"})

        if not answer or answer.strip() == "":
            return JsonResponse({"error": "Answer empty"})

        Label.objects.create(
            user=request.user,
            task=task,
            answer=answer
        )

        profile = request.user.profile
        profile.xp += 10
        profile.level = (profile.xp // 100) + 1
        profile.save()

        task.delete()

        next_task = Task.objects.first()

        if next_task:
            return JsonResponse({
                "success": True,
                "task_id": next_task.id,
                "task_text": next_task.text,
                "xp": profile.xp,
                "level": profile.level
            })
        else:
            return JsonResponse({
                "success": True,
                "task_id": None
            })