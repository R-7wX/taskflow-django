from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Task


class AuthAndTaskTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="alice",
            email="alice@example.com",
            password="StrongPassword123!",
        )
        self.other_user = User.objects.create_user(
            username="bob",
            email="bob@example.com",
            password="StrongPassword123!",
        )

    def test_home_anonymous_renders(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "TaskFlow")

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('dashboard')}")

    def test_register_creates_user_and_logs_in(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "charlie",
                "email": "charlie@example.com",
                "password1": "StrongPassword123!",
                "password2": "StrongPassword123!",
            },
        )
        self.assertRedirects(response, reverse("dashboard"))
        self.assertTrue(User.objects.filter(username="charlie").exists())

    def test_task_crud_and_toggle(self):
        self.client.login(username="alice", password="StrongPassword123!")

        # Create
        response = self.client.post(
            reverse("task_create"),
            {"title": "Learn Django", "description": "Build TaskFlow", "priority": "high"},
        )
        self.assertRedirects(response, reverse("dashboard"))
        task = Task.objects.get(title="Learn Django")
        self.assertEqual(task.user, self.user)
        self.assertFalse(task.is_completed)

        # Toggle
        self.client.post(reverse("task_toggle", args=[task.pk]))
        task.refresh_from_db()
        self.assertTrue(task.is_completed)

        # Update
        self.client.post(
            reverse("task_update", args=[task.pk]),
            {"title": "Master Django", "description": "Updated", "priority": "medium", "is_completed": True},
        )
        task.refresh_from_db()
        self.assertEqual(task.title, "Master Django")

        # Delete
        self.client.post(reverse("task_delete", args=[task.pk]))
        self.assertFalse(Task.objects.filter(pk=task.pk).exists())

    def test_user_cannot_modify_other_users_task(self):
        task = Task.objects.create(user=self.user, title="Private Task")
        self.client.login(username="bob", password="StrongPassword123!")

        self.assertEqual(self.client.get(reverse("task_update", args=[task.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("task_toggle", args=[task.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("task_delete", args=[task.pk])).status_code, 404)

    def test_quick_add_and_search_filter(self):
        self.client.login(username="alice", password="StrongPassword123!")

        response = self.client.post(
            reverse("task_quick_add"),
            {"title": "Submit borntoDev project", "priority": "high"},
        )
        self.assertRedirects(response, reverse("dashboard"))
        self.assertTrue(Task.objects.filter(user=self.user, title="Submit borntoDev project", priority="high").exists())

        Task.objects.create(user=self.user, title="Read documentation", priority="low")

        filtered = self.client.get(reverse("dashboard"), {"q": "borntoDev", "priority": "high"})
        self.assertContains(filtered, "Submit borntoDev project")
        self.assertNotContains(filtered, "Read documentation")

    def test_clear_completed_and_high_view(self):
        self.client.login(username="alice", password="StrongPassword123!")
        Task.objects.create(user=self.user, title="Done task", is_completed=True)
        Task.objects.create(user=self.user, title="Urgent task", priority="high", is_completed=False)

        high_view = self.client.get(reverse("dashboard"), {"status": "high"})
        self.assertContains(high_view, "Urgent task")
        self.assertNotContains(high_view, "Done task")

        self.client.post(reverse("task_clear_completed"))
        self.assertFalse(Task.objects.filter(user=self.user, title="Done task").exists())
        self.assertTrue(Task.objects.filter(user=self.user, title="Urgent task").exists())
