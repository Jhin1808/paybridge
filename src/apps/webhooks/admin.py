from django.contrib import admin

from apps.webhooks.models import WebhookDelivery, WebhookEndpoint


@admin.register(WebhookEndpoint)
class WebhookEndpointAdmin(admin.ModelAdmin):
    list_display = ("url", "organization", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("url", "organization__name")
    readonly_fields = ("id", "secret", "created_at", "updated_at")


@admin.register(WebhookDelivery)
class WebhookDeliveryAdmin(admin.ModelAdmin):
    list_display = ("id", "endpoint", "event_type", "status", "attempts", "created_at")
    list_filter = ("status", "event_type")
    search_fields = ("id",)
    readonly_fields = ("id", "created_at", "delivered_at", "last_attempt_at")
    ordering = ("-created_at",)
