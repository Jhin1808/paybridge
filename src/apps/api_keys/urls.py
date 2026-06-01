from __future__ import annotations

from django.urls import path

from apps.api_keys.views import APIKeyListCreateView, APIKeyRevokeView

urlpatterns = [
    path("", APIKeyListCreateView.as_view(), name="api-key-list"),
    path("<uuid:pk>/revoke", APIKeyRevokeView.as_view(), name="api-key-revoke"),
]
