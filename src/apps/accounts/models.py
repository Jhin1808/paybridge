# =============================================================================
# ASSIGNMENT 2.1 + 2.2 — User, Organization, Membership  (Week 2)
# =============================================================================
# Models you must implement below. Each one has clear acceptance
# criteria; the factory fixtures in tests/conftest.py match these
# signatures, so build to those.
#
# Recruiter signal: "Custom user model with email login + multi-tenant
# org model" is in virtually every FinTech job description.
# =============================================================================

from __future__ import annotations

import uuid

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    """Manager keyed on email, not username."""

    use_in_migrations = True

    def _create_user(self, email: str, password: str | None, **extra_fields) -> "User":
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email: str, password: str | None = None, **extra_fields) -> "User":
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email: str, password: str | None = None, **extra_fields) -> "User":
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        if not extra_fields.get("is_staff") or not extra_fields.get("is_superuser"):
            raise ValueError("Superuser must have is_staff=True and is_superuser=True")
        return self._create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Custom user — email login, no username.

    Acceptance criteria:
    - USERNAME_FIELD = "email"
    - REQUIRED_FIELDS = []
    - email is unique + case-insensitive (store lower)
    - created_at, updated_at timestamps
    - is_active, is_staff, is_superuser, date_joined present
    - objects = UserManager()
    - __str__ returns the email
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, db_index=True)
    full_name = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []

    objects = UserManager()  # type: ignore[assignment]

    class Meta:
        ordering = ("-date_joined",)
        indexes = [models.Index(fields=["email"])]

    def __str__(self) -> str:  # pragma: no cover — trivial
        return self.email

    def save(self, *args, **kwargs) -> None:  # pragma: no cover — trivial
        if self.email:
            self.email = self.email.lower()
        super().save(*args, **kwargs)


class Organization(models.Model):
    """A tenant. All money and keys belong to one Organization.

    Acceptance criteria:
    - id = UUID PK
    - name (CharField, max 100)
    - slug (SlugField, unique, indexed) — used in URLs
    - created_at, updated_at
    - related_name="organizations" if you wire M2M through Membership
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("name",)

    def __str__(self) -> str:  # pragma: no cover
        return self.name


class Membership(models.Model):
    """Through-model: ties a User to an Organization with a role.

    Acceptance criteria:
    - user FK -> accounts.User, on_delete=CASCADE
    - organization FK -> Organization, on_delete=CASCADE
    - role in {"owner", "admin", "developer", "viewer"}
    - unique_together = (user, organization)
    - created_at, updated_at
    - helper method `is_owner`, `is_admin_or_owner`
    """

    ROLE_OWNER = "owner"
    ROLE_ADMIN = "admin"
    ROLE_DEVELOPER = "developer"
    ROLE_VIEWER = "viewer"
    ROLE_CHOICES = [
        (ROLE_OWNER, "Owner"),
        (ROLE_ADMIN, "Admin"),
        (ROLE_DEVELOPER, "Developer"),
        (ROLE_VIEWER, "Viewer"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="memberships")
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="memberships"
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_VIEWER)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "organization")
        ordering = ("organization", "role")

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.user} @ {self.organization} ({self.role})"

    @property
    def is_owner(self) -> bool:
        return self.role == self.ROLE_OWNER

    @property
    def is_admin_or_owner(self) -> bool:
        return self.role in (self.ROLE_OWNER, self.ROLE_ADMIN)


# =============================================================================
# ASSIGNMENT 4.6 — AuditLog model  (Week 4)
# =============================================================================
# Append this model so the AuditLogMiddleware (src/core/middleware/audit.py)
# can persist rows.
#
# Acceptance criteria:
# - All fields the middleware references: actor_user (FK null),
#   api_key (string or FK), organization (FK null), method, path,
#   status_code, ip, user_agent, request_id, payload_hash, timestamp.
# - Indexes on (organization, -timestamp) and (request_id).
# =============================================================================
class AuditLog(models.Model):
    """Append-only audit trail. Never updated or deleted by app code."""

    id = models.BigAutoField(primary_key=True)
    actor_user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="audit_entries"
    )
    api_key = models.CharField(max_length=64, blank=True)
    organization = models.ForeignKey(
        Organization, on_delete=models.SET_NULL, null=True, blank=True, related_name="audit_entries"
    )
    method = models.CharField(max_length=10)
    path = models.CharField(max_length=500)
    status_code = models.PositiveSmallIntegerField()
    ip = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=500, blank=True)
    request_id = models.CharField(max_length=64, db_index=True)
    payload_hash = models.CharField(max_length=64, blank=True)
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ("-timestamp",)
        indexes = [
            models.Index(fields=("organization", "-timestamp")),
        ]

    def __str__(self) -> str:  # pragma: no cover
        return f"[{self.timestamp:%Y-%m-%d %H:%M}] {self.method} {self.path} -> {self.status_code}"
