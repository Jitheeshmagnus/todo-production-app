from rest_framework import viewsets, permissions
from .models import Task
from .serializers import TaskSerializer
from .tasks import send_task_reminder
from django.utils import timezone   



class TaskViewSet(viewsets.ModelViewSet):

    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return Task.objects.none()
        return Task.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        task = serializer.save(user=self.request.user)
        if task.reminder_time:
            eta = task.reminder_time

            # If reminder_time is in the past, run soon
            if eta <= timezone.now():
                send_task_reminder.apply_async(args=[task.id], countdown=5)
            else:
                send_task_reminder.apply_async(args=[task.id], eta=eta)