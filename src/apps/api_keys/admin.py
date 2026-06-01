from django.contrib import admin

from apps.api_keys.models import APIKey


@admin.register(APIKey)
class APIKeyAdmin(admin.ModelAdmin):
    list_display = ("name", "organization", "prefix", "created_at", "revoked_at")
    list_filter = ("organization",)
    search_fields = ("name", "prefix", "organization__name")
    readonly_fields = ("hashed_key",)
