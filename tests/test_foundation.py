import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "redirect_rescue.settings")

import django
django.setup()

from django.test import TestCase
from django.urls import reverse
from rescue_core.models import Membership, Workspace
from django.contrib.auth import get_user_model

class FoundationTests(TestCase):
    databases = {"default"}

    def test_health_endpoint(self):
        response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_workspace_membership_is_unique(self):
        user = get_user_model().objects.create_user(username="owner", password="safe-pass-123")
        workspace = Workspace.objects.create(name="Acme", slug="acme")
        Membership.objects.create(user=user, workspace=workspace, role=Membership.Role.OWNER)
        with self.assertRaises(Exception):
            Membership.objects.create(user=user, workspace=workspace, role=Membership.Role.VIEWER)

