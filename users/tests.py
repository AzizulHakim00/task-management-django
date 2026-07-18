from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class UserAccountTests(TestCase):
    def test_registration_creates_and_logs_in_user(self):
        response = self.client.post(
            reverse("users:register"),
            {
                "username": "newuser",
                "email": "new@example.com",
                "first_name": "New",
                "last_name": "User",
                "password1": "A-strong-password-123",
                "password2": "A-strong-password-123",
            },
        )
        self.assertRedirects(response, reverse("tasks:dashboard"))
        user = User.objects.get(username="newuser")
        self.assertEqual(user.email, "new@example.com")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_duplicate_email_is_rejected_case_insensitively(self):
        User.objects.create_user(username="existing", email="person@example.com")
        response = self.client.post(
            reverse("users:register"),
            {
                "username": "another",
                "email": "PERSON@example.com",
                "password1": "A-strong-password-123",
                "password2": "A-strong-password-123",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "email already exists")
        self.assertFalse(User.objects.filter(username="another").exists())

    def test_profile_requires_login_and_can_be_updated(self):
        user = User.objects.create_user(
            username="aziz",
            email="old@example.com",
            password="strong-pass-123",
        )
        url = reverse("users:profile")
        self.assertRedirects(self.client.get(url), f"{reverse('login')}?next={url}")
        self.client.login(username="aziz", password="strong-pass-123")
        response = self.client.post(
            url,
            {"first_name": "Azizul", "last_name": "Hakim", "email": "new@example.com"},
        )
        self.assertRedirects(response, url)
        user.refresh_from_db()
        self.assertEqual(user.get_full_name(), "Azizul Hakim")
        self.assertEqual(user.email, "new@example.com")
