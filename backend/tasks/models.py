from django.db import models
from django.contrib.auth.models import User


class Task(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="tasks",
    )

    title = models.CharField(max_length=255)

    completed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    reminder_time = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.title
