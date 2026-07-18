from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Task


class TaskFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="aziz", password="strong-pass-123")
        self.other = User.objects.create_user(username="other", password="strong-pass-123")
        self.task = Task.objects.create(
            owner=self.user,
            title="Prepare project report",
            priority=Task.Priority.HIGH,
            due_date=timezone.localdate() + timedelta(days=2),
        )

    def test_home_and_health_are_public(self):
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)
        response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("tasks:dashboard"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('tasks:dashboard')}")

    def test_user_only_sees_their_own_tasks(self):
        Task.objects.create(owner=self.other, title="Private task")
        self.client.login(username="aziz", password="strong-pass-123")
        response = self.client.get(reverse("tasks:dashboard"))
        self.assertContains(response, "Prepare project report")
        self.assertNotContains(response, "Private task")

    def test_create_task_assigns_logged_in_owner(self):
        self.client.login(username="aziz", password="strong-pass-123")
        response = self.client.post(
            reverse("tasks:create"),
            {
                "title": "Finish Django project",
                "description": "Complete the main workflow",
                "priority": Task.Priority.MEDIUM,
                "status": Task.Status.IN_PROGRESS,
                "due_date": "",
            },
        )
        self.assertRedirects(response, reverse("tasks:dashboard"))
        created = Task.objects.get(title="Finish Django project")
        self.assertEqual(created.owner, self.user)

    def test_short_title_is_rejected(self):
        self.client.login(username="aziz", password="strong-pass-123")
        response = self.client.post(
            reverse("tasks:create"),
            {"title": "No", "priority": "low", "status": "todo", "due_date": ""},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "at least 3 characters")

    def test_user_cannot_edit_or_delete_another_users_task(self):
        private_task = Task.objects.create(owner=self.other, title="Other user's task")
        self.client.login(username="aziz", password="strong-pass-123")
        self.assertEqual(
            self.client.get(reverse("tasks:edit", args=[private_task.pk])).status_code,
            404,
        )
        self.assertEqual(
            self.client.post(reverse("tasks:delete", args=[private_task.pk])).status_code,
            404,
        )
        self.assertTrue(Task.objects.filter(pk=private_task.pk).exists())

    def test_edit_task(self):
        self.client.login(username="aziz", password="strong-pass-123")
        response = self.client.post(
            reverse("tasks:edit", args=[self.task.pk]),
            {
                "title": "Updated project report",
                "description": "Ready for review",
                "priority": Task.Priority.LOW,
                "status": Task.Status.IN_PROGRESS,
                "due_date": self.task.due_date.isoformat(),
            },
        )
        self.assertRedirects(response, reverse("tasks:dashboard"))
        self.task.refresh_from_db()
        self.assertEqual(self.task.title, "Updated project report")
        self.assertEqual(self.task.status, Task.Status.IN_PROGRESS)

    def test_toggle_task_completion_and_reopen(self):
        self.client.login(username="aziz", password="strong-pass-123")
        url = reverse("tasks:toggle", args=[self.task.pk])
        self.client.post(url)
        self.task.refresh_from_db()
        self.assertEqual(self.task.status, Task.Status.DONE)
        self.assertIsNotNone(self.task.completed_at)
        self.client.post(url)
        self.task.refresh_from_db()
        self.assertEqual(self.task.status, Task.Status.TODO)
        self.assertIsNone(self.task.completed_at)

    def test_toggle_rejects_get(self):
        self.client.login(username="aziz", password="strong-pass-123")
        response = self.client.get(reverse("tasks:toggle", args=[self.task.pk]))
        self.assertEqual(response.status_code, 405)

    def test_delete_task(self):
        self.client.login(username="aziz", password="strong-pass-123")
        url = reverse("tasks:delete", args=[self.task.pk])
        self.assertContains(self.client.get(url), "Delete this task?")
        self.assertRedirects(self.client.post(url), reverse("tasks:dashboard"))
        self.assertFalse(Task.objects.filter(pk=self.task.pk).exists())

    def test_search_and_filter(self):
        Task.objects.create(owner=self.user, title="Buy groceries", status=Task.Status.DONE)
        self.client.login(username="aziz", password="strong-pass-123")
        response = self.client.get(
            reverse("tasks:dashboard"),
            {"q": "groceries", "status": Task.Status.DONE},
        )
        self.assertContains(response, "Buy groceries")
        self.assertNotContains(response, "Prepare project report")

    def test_overdue_property(self):
        self.task.due_date = timezone.localdate() - timedelta(days=1)
        self.task.save()
        self.assertTrue(self.task.is_overdue)
        self.task.status = Task.Status.DONE
        self.task.save()
        self.assertFalse(self.task.is_overdue)
