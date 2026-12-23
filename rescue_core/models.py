from django.conf import settings
from django.db import models

class Workspace(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=120, unique=True)
    brand_name = models.CharField(max_length=120, default="Redirect Rescue")
    created_at = models.DateTimeField(auto_now_add=True)

class Membership(models.Model):
    class Role(models.TextChoices):
        OWNER = "owner", "Owner"
        EDITOR = "editor", "Editor"
        VIEWER = "viewer", "Viewer"
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE)
    role = models.CharField(max_length=12, choices=Role.choices)
    class Meta:
        constraints = [models.UniqueConstraint(fields=("user", "workspace"), name="unique_workspace_membership")]

