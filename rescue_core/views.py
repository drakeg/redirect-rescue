from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from functools import wraps

from .models import Membership


def workspace_role_required(*roles):
    """Require login and a membership role for the workspace in the URL."""
    allowed = set(roles)

    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(request, *args, **kwargs):
            workspace_slug = kwargs.get("workspace_slug")
            if not workspace_slug:
                raise PermissionDenied("workspace_slug is required")
            membership = Membership.objects.filter(
                user=request.user, workspace__slug=workspace_slug
            ).first()
            if membership is None or membership.role not in allowed:
                raise PermissionDenied("insufficient workspace role")
            request.workspace_membership = membership
            return view(request, *args, **kwargs)
        return wrapped
    return decorator

def health(request):
    return JsonResponse({"status": "ok", "service": "redirect-rescue"})

