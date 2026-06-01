"""Serializers for the accounts app."""
from __future__ import annotations

from rest_framework import serializers

from apps.accounts.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "email", "full_name", "is_active", "date_joined")
        read_only_fields = ("id", "is_active", "date_joined")


class SignupSerializer(serializers.Serializer):
    """Accepts { email, password, full_name, organization_name }."""

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=12)
    full_name = serializers.CharField(required=False, allow_blank=True, max_length=255)
    organization_name = serializers.CharField(required=False, max_length=100)

    def validate_email(self, value: str) -> str:
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Email is already registered")
        return value.lower()
