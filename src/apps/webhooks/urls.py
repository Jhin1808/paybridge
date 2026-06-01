from __future__ import annotations

from django.urls import path

from apps.webhooks.views import WebhookEndpointListCreateView

urlpatterns = [
    path("", WebhookEndpointListCreateView.as_view(), name="webhook-endpoint-list"),
]
