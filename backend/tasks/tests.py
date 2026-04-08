from django.test import TestCase

import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from tasks.models import Task

@pytest.mark.django_db
def test_create_task():
    user = User.objects.create_user(username="test", password="12345")

    client = APIClient()
    client.force_authenticate(user=user)

    response = client.post("/api/tasks/", {
        "title": "Test Task",
        "completed": False
    })

    assert response.status_code == 201
    assert Task.objects.count() == 1
