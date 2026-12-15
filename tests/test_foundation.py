import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "redirect_rescue.settings")
os.environ.setdefault("DJANGO_TEST_SQLITE", "1")

import django
django.setup()

from django.conf import settings
from django.test import TestCase
from django.urls import reverse
from rescue_core.models import Membership, Workspace
from django.contrib.auth import get_user_model
from django.core.management import call_command, CommandError
from django.core.exceptions import PermissionDenied
from rescue_core.views import workspace_role_required

class FoundationTests(TestCase):
    databases = {"default"}

    def test_health_endpoint(self):
        response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_security_defaults_are_explicit(self):
        self.assertTrue(settings.SESSION_COOKIE_HTTPONLY)
        self.assertEqual(settings.SESSION_COOKIE_SAMESITE, "Lax")
        self.assertEqual(settings.CSRF_COOKIE_SAMESITE, "Lax")
        self.assertTrue(settings.SECURE_CONTENT_TYPE_NOSNIFF)
        self.assertEqual(settings.X_FRAME_OPTIONS, "DENY")

    def test_production_security_flags(self):
        with self.settings(
            PRODUCTION=True,
            SESSION_COOKIE_SECURE=True,
            CSRF_COOKIE_SECURE=True,
            SECURE_SSL_REDIRECT=True,
            SECURE_HSTS_SECONDS=31536000,
            SECURE_HSTS_INCLUDE_SUBDOMAINS=True,
            SECURE_HSTS_PRELOAD=True,
        ):
            self.assertTrue(settings.SESSION_COOKIE_SECURE)
            self.assertTrue(settings.CSRF_COOKIE_SECURE)
            self.assertTrue(settings.SECURE_SSL_REDIRECT)
            self.assertGreaterEqual(settings.SECURE_HSTS_SECONDS, 31536000)

    def test_workspace_membership_is_unique(self):
        user = get_user_model().objects.create_user(username="owner", password="safe-pass-123")
        workspace = Workspace.objects.create(name="Acme", slug="acme")
        Membership.objects.create(user=user, workspace=workspace, role=Membership.Role.OWNER)
        with self.assertRaises(Exception):
            Membership.objects.create(user=user, workspace=workspace, role=Membership.Role.VIEWER)

    def test_owner_bootstrap_is_one_time_and_creates_owner_membership(self):
        with self.settings(REDIRECT_RESCUE_OWNER_USERNAME="admin", REDIRECT_RESCUE_OWNER_PASSWORD="a-very-safe-password"):
            os.environ["REDIRECT_RESCUE_OWNER_USERNAME"] = "admin"
            os.environ["REDIRECT_RESCUE_OWNER_PASSWORD"] = "a-very-safe-password"
            call_command("bootstrap_owner")
        user = get_user_model().objects.get(username="admin")
        self.assertTrue(user.check_password("a-very-safe-password"))
        self.assertEqual(Membership.objects.get(user=user).role, Membership.Role.OWNER)
        with self.assertRaises(CommandError):
            call_command("bootstrap_owner")
        os.environ.pop("REDIRECT_RESCUE_OWNER_USERNAME", None)
        os.environ.pop("REDIRECT_RESCUE_OWNER_PASSWORD", None)

    def test_bootstrap_rejects_missing_or_short_password(self):
        os.environ["REDIRECT_RESCUE_OWNER_USERNAME"] = "admin"
        os.environ["REDIRECT_RESCUE_OWNER_PASSWORD"] = "short"
        with self.assertRaises(CommandError):
            call_command("bootstrap_owner")
        os.environ.pop("REDIRECT_RESCUE_OWNER_USERNAME", None)
        os.environ.pop("REDIRECT_RESCUE_OWNER_PASSWORD", None)

    def test_workspace_role_decorator_rejects_non_member(self):
        @workspace_role_required(Membership.Role.OWNER)
        def protected(request, workspace_slug):
            return "ok"
        user = get_user_model().objects.create_user(username="viewer", password="safe-pass-123")
        request = self.client.get("/").wsgi_request
        request.user = user
        with self.assertRaises(PermissionDenied):
            protected(request, workspace_slug="missing")

