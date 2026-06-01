"""REST views for the webhooks app."""
from __future__ import annotations

import secrets

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import Membership
from apps.webhooks.models import WebhookEndpoint
from apps.webhooks.serializers import WebhookEndpointSerializer
from apps.webhooks.signing import validate_endpoint_url
from core.exceptions import PermissionDenied


class WebhookEndpointListCreateView(generics.ListCreateAPIView):
    serializer_class = WebhookEndpointSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return WebhookEndpoint.objects.filter(organization=self.request.organization)

    def create(self, request, *args, **kwargs):
        ser = self.get_serializer(data=request.data)
        ser.is_valid(raise_exception=True)
        validate_endpoint_url(ser.validated_data["url"])
        # Secret shown once, then we never re-display it.
        secret = secrets.token_hex(32)
        ep = WebhookEndpoint.objects.create(
            organization=request.organization,
            url=ser.validated_data["url"],
            secret=secret,
            description=ser.validated_data.get("description", ""),
            enabled_events=ser.validated_data.get("enabled_events", []),
        )
        return Response(
            {**WebhookEndpointSerializer(ep).data, "secret": secret, "secret_shown_once": True},
            status=status.HTTP_201_CREATED,
        )
