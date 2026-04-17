from django.db import models
from django.contrib.auth.models import User


class Task(models.Model):
    text = models.TextField()
    language = models.CharField(max_length=50)

    def __str__(self):
        return self.text


class Label(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    task = models.ForeignKey(Task, on_delete=models.CASCADE)
    answer = models.TextField()

    def __str__(self):
        return f"{self.user} - {self.task}"
