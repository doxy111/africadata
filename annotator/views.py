from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import Task, Label
from django.db.models import Count
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
import csv


def home(request):
    return render(request, 'home.html')


def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        if username and password:
            User.objects.create_user(username=username, password=password)
            return redirect('/login/')

    return render(request, 'signup.html')


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('/work/')

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('/')


def work(request):
    if not request.user.is_authenticated:
        return redirect('/login/')

    labeled_task_ids = Label.objects.filter(
        user=request.user
    ).values_list('task_id', flat=True)

    remaining_tasks = Task.objects.exclude(id__in=labeled_task_ids)

    task = remaining_tasks.first()

    completed = Label.objects.filter(user=request.user).count()
    remaining = remaining_tasks.count()

    if request.method == "POST":
        answer = request.POST.get("label")

        if task and answer:
            Label.objects.create(
                user=request.user,
                task=task,
                answer=answer
            )

        return redirect('/work/')

    return render(request, 'work.html', {
        'task': task,
        'completed': completed,
        'remaining': remaining
    })


def export_data(request):
    if not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=401)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="labels.csv"'

    writer = csv.writer(response)
    writer.writerow(['User', 'Text', 'Language', 'Answer'])

    labels = Label.objects.select_related('task', 'user')

    for label in labels:
        writer.writerow([
            label.user.username,
            label.task.text,
            label.task.language,
            label.answer
        ])

    return response


def upload_tasks(request):
    if not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=401)

    if request.method == "POST":
        file = request.FILES.get("file")

        if file:
            decoded = file.read().decode('utf-8').splitlines()
            reader = csv.DictReader(decoded)

            for row in reader:
                Task.objects.create(
                    text=row['text'],
                    language=row['language']
                )

        return redirect('/')

    return render(request, 'upload.html')


def leaderboard(request):
    data = (
        Label.objects
        .values('user__username')
        .annotate(total=Count('id'))
        .order_by('-total')
    )

    return render(request, 'leaderboard.html', {'data': data})