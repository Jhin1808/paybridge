"""Serializers for the api_keys app."""
from __future__ import annotations

from rest_framework import serializers

from apps.api_keys.models import APIKey


class APIKeySerializer(serializers.ModelSerializer):
    class Meta:
        model = APIKey
        fields = (
            "id",
            "name",
            "prefix",
            "scopes",
            "created_at",
            "expires_at",
            "revoked_at",
            "last_used_at",
        )
        read_only_fields = fields


class APIKeyCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    test_mode = serializers.BooleanField(default=True)
    scopes = serializers.ListField(child=serializers.CharField(), required=False, default=list)
