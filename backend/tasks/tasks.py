from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone
from django.db import transaction
from .models import Task

@shared_task(
    bind=True,
    autoretry_for=(Exception,),   # retry on any exception
    retry_backoff=30,             # exponential backoff (30s, 60s, 120s...)
    retry_kwargs={"max_retries": 5},
    retry_jitter=True
)
def send_task_reminder(self, task_id: int):
    try:
        # Use select_related to avoid extra queries
        task = Task.objects.select_related("user").get(id=task_id)

        # Guard: do not send if already completed
        if task.completed:
            return "Task already completed. Skipping reminder."

        # Guard: do not send if reminder_time is in the future (misfire)
        if task.reminder_time and task.reminder_time > timezone.now():
            return "Reminder time not reached. Skipping."

        subject = f"Reminder: {task.title}"
        message = f"Hi {task.user.username},\n\nDon't forget: {task.title}\n"
        recipient_list = [task.user.email] if task.user.email else []

        if not recipient_list:
            return "User has no email. Skipping."

        # Send email
        send_mail(
            subject=subject,
            message=message,
            from_email=None,  # uses DEFAULT_FROM_EMAIL
            recipient_list=recipient_list,
            fail_silently=False,
        )

        return "Reminder email sent."

    except Task.DoesNotExist:
        # No retry for not-found
        return "Task not found. Skipping."

    except Exception as exc:
        # Let Celery retry
        raise self.retry(exc=exc)

    