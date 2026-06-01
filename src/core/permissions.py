"""DRF permission classes."""
from __future__ import annotations

from rest_framework.permissions import BasePermission


class IsOrgMember(BasePermission):
    """Authenticated user must be a member of `request.organization`.

    Tenant middleware sets `request.organization`. If it's missing,
    the request is rejected — never trust client input.
    """

    message = "You are not a member of this organization."

    def has_permission(self, request, view) -> bool:
        org = getattr(request, "organization", None)
        user = getattr(request, "user", None)
        if not user or not user.is_authenticated:
            return False
        if org is None:
            return False
        return org.membership_set.filter(user=user).exists()


class HasAPIKeyScope(BasePermission):
    """API key must include the required scope (e.g. 'payments:write').

    Set on the view: `required_scopes = ["payments:write"]`.
    """

    message = "API key missing required scope."

    def has_permission(self, request, view) -> bool:
        required = getattr(view, "required_scopes", None) or []
        if not required:
            return True
        auth = request.auth
        if auth is None:
            return False
        key_scopes = set(getattr(auth, "scopes", []) or [])
        return all(s in key_scopes for s in required)


class IsOwnerOrReadOnly(BasePermission):
    """Generic object-level permission: write only by the org owner."""

    def has_object_permission(self, request, view, obj) -> bool:
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        org = getattr(request, "organization", None)
        if org is None:
            return False
        membership = org.membership_set.filter(user=request.user).first()
        return bool(membership and membership.role == "owner")
