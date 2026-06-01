"""Views for issuing and revoking API keys."""
from __future__ import annotations

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import Membership
from apps.api_keys.models import APIKey
from apps.api_keys.serializers import APIKeyCreateSerializer, APIKeySerializer
from core.exceptions import PermissionDenied


def _require_owner_role(request) -> Membership:
    membership = (
        Membership.objects.filter(user=request.user, organization=request.organization)
        .select_related("organization", "user")
        .first()
    )
    if not membership or not membership.is_admin_or_owner:
        raise PermissionDenied("Only owners and admins can manage API keys")
    return membership


class APIKeyListCreateView(generics.ListCreateAPIView):
    """GET/POST /api/v1/api-keys/"""

    permission_classes = [IsAuthenticated]
    serializer_class = APIKeySerializer

    def get_queryset(self):
        return APIKey.objects.filter(organization=self.request.organization).order_by("-created_at")

    def create(self, request, *args, **kwargs):
        _require_owner_role(request)
        ser = APIKeyCreateSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        # TODO(week-2, assignment 2.4): generate the raw key here, return it ONCE.
        #
        #   raw = APIKey.generate_raw(test_mode=ser.validated_data.get("test_mode", True))
        #   key = APIKey.objects.create(
        #       organization=request.organization,
        #       name=ser.validated_data["name"],
        #       prefix=raw[:12],
        #       hashed_key=APIKey.hash(raw),
        #       scopes=ser.validated_data.get("scopes", []),
        #       created_by=request.user,
        #   )
        #   return Response(
        #       {**APIKeySerializer(key).data, "raw_key": raw, "raw_key_shown_once": True},
        #       status=201,
        #   )
        raise NotImplementedError("APIKeyListCreateView — see assignment 2.4")


class APIKeyRevokeView(generics.GenericAPIView):
    """POST /api/v1/api-keys/{id}/revoke"""

    permission_classes = [IsAuthenticated]

    def post(self, request, pk: str, *args, **kwargs):
        _require_owner_role(request)
        key = APIKey.objects.filter(id=pk, organization=request.organization).first()
        if not key:
            from core.exceptions import NotFound
            raise NotFound("API key not found")
        key.revoke()
        return Response(APIKeySerializer(key).data)
