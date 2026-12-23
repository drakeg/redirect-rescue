import os

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.db import transaction

from rescue_core.models import Membership, Workspace


class Command(BaseCommand):
    help = "Create the initial owner and workspace exactly once."

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        if User.objects.exists():
            raise CommandError("Bootstrap is disabled after the first user exists.")

        username = os.environ.get("REDIRECT_RESCUE_OWNER_USERNAME")
        password = os.environ.get("REDIRECT_RESCUE_OWNER_PASSWORD")
        workspace_name = os.environ.get("REDIRECT_RESCUE_WORKSPACE_NAME", "Redirect Rescue")
        workspace_slug = os.environ.get("REDIRECT_RESCUE_WORKSPACE_SLUG", "redirect-rescue")
        if not username or not password:
            raise CommandError("REDIRECT_RESCUE_OWNER_USERNAME and REDIRECT_RESCUE_OWNER_PASSWORD are required.")
        if len(password) < 12:
            raise CommandError("REDIRECT_RESCUE_OWNER_PASSWORD must be at least 12 characters.")

        user = User.objects.create_user(username=username, password=password)
        workspace = Workspace.objects.create(name=workspace_name, slug=workspace_slug)
        Membership.objects.create(user=user, workspace=workspace, role=Membership.Role.OWNER)
        self.stdout.write(self.style.SUCCESS(f"Created owner {username} for workspace {workspace.slug}."))
