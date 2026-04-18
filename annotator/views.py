from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
import csv
from io import TextIOWrapper
from datetime import datetime, timedelta
from django.utils.timezone import now

from .models import Task, Label, Profile, Badge, UserBadge


# 🏆 BADGES
def give_badges(user):
    total = Label.objects.filter(user=user).count()

    rules = [
        (1, "First Task", "Completed your first task"),
        (10, "10 Tasks", "Completed 10 tasks"),
        (50, "50 Tasks", "Completed 50 tasks"),
        (100, "100 Tasks", "Completed 100 tasks"),
    ]

    for count, name, desc in rules:
        if total >= count:
            badge, _ = Badge.objects.get_or_create(name=name, description=desc)

            if not UserBadge.objects.filter(user=user, badge=badge).exists():
                UserBadge.objects.create(user=user, badge=badge)


# 🏠 HOME (ANTI-CHEAT + STREAK + XP)
def home(request):
    task = Task.objects.first()

    if not task:
        return render(request, 'home.html', {'task': None})

    error = None
    leveled_up = False
    new_level = None
    streak_updated = False

    if request.method == "POST":
        if request.user.is_authenticated:
            user = request.user
            profile = user.profile
            answer = request.POST.get("answer")

            if not answer or answer.strip() == "":
                error = "Answer cannot be empty"

            else:
                exists = Label.objects.filter(
                    user=user,
                    task=task,
                    answer=answer
                ).exists()

                last_label = Label.objects.filter(user=user).order_by('-created_at').first()

                too_fast = False
                if last_label:
                    time_diff = datetime.now() - last_label.created_at.replace(tzinfo=None)
                    if time_diff.total_seconds() < 3:
                        too_fast = True

                if exists:
                    error = "You already submitted this answer"

                elif too_fast:
                    error = "Slow down! You're submitting too fast 🚫"

                else:
                    old_level = profile.level

                    Label.objects.create(
                        user=user,
                        task=task,
                        answer=answer,
                        used_ai=False
                    )

                    # ⭐ STREAK LOGIC
                    today = now().date()

                    if profile.last_active == today:
                        pass
                    elif profile.last_active == today - timedelta(days=1):
                        profile.streak += 1
                        streak_updated = True
                    else:
                        profile.streak = 1
                        streak_updated = True

                    profile.last_active = today

                    # XP SYSTEM
                    profile.xp += 10
                    profile.level = (profile.xp // 100) + 1

                    if profile.level > old_level:
                        leveled_up = True
                        new_level = profile.level

                    profile.save()
                    give_badges(user)

                    task.delete()

                    return render(request, 'home.html', {
                        'task': Task.objects.first(),
                        'leveled_up': leveled_up,
                        'new_level': new_level,
                        'streak_updated': streak_updated,
                        'streak': profile.streak
                    })

    return render(request, 'home.html', {
        'task': task,
        'error': error
    })


# 🏆 LEADERBOARD
def leaderboard(request):
    users = User.objects.all()

    data = []

    for user in users:
        profile = user.profile
        total = Label.objects.filter(user=user).count()

        data.append({
            'username': user.username,
            'xp': profile.xp,
            'level': profile.level,
            'labels': total
        })

    data = sorted(data, key=lambda x: x['xp'], reverse=True)

    return render(request, 'leaderboard.html', {'users': data})


# 📊 DASHBOARD
@login_required
def dashboard(request):
    user = request.user
    profile = user.profile

    total = Label.objects.filter(user=user).count()
    ai_used = Label.objects.filter(user=user, used_ai=True).count()

    ai_percentage = round((ai_used / total) * 100) if total > 0 else 0

    progress = profile.xp % 100
    badges = UserBadge.objects.filter(user=user)

    today = now().date()
    last_7_days = []

    for i in range(7):
        day = today - timedelta(days=i)

        count = Label.objects.filter(
            user=user,
            created_at__date=day
        ).count()

        last_7_days.append({
            'date': day.strftime("%a"),
            'count': count
        })

    last_7_days.reverse()

    return render(request, 'dashboard.html', {
        'total_labels': total,
        'ai_percentage': ai_percentage,
        'xp': profile.xp,
        'level': profile.level,
        'progress': progress,
        'badges': badges,
        'analytics': last_7_days
    })


# 🔐 AUTH
def signup_view(request):
    if request.method == "POST":
        User.objects.create_user(
            username=request.POST.get("username"),
            password=request.POST.get("password")
        )
        return redirect('login')

    return render(request, 'signup.html')


def login_view(request):
    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST.get("username"),
            password=request.POST.get("password")
        )

        if user:
            login(request, user)
            return redirect('home')

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


# 📤 UPLOAD
@login_required
def upload_tasks(request):
    if request.method == "POST":
        file = request.FILES['file']
        reader = csv.reader(TextIOWrapper(file.file, encoding='utf-8'))

        for row in reader:
            Task.objects.create(text=row[0], language=row[1])

        return redirect('home')

    return render(request, 'upload.html')