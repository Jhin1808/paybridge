"""REST views for the payments app.

All views filter by `request.organization` — never trust client input.
"""
from __future__ import annotations

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.payments import services
from apps.payments.models import Charge, PaymentIntent, Refund
from apps.payments.serializers import (
    ChargeSerializer,
    PaymentIntentSerializer,
    RefundSerializer,
)


class PaymentIntentListCreateView(generics.ListCreateAPIView):
    serializer_class = PaymentIntentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            PaymentIntent.objects
            .filter(organization=self.request.organization)
            .select_related("organization", "created_by")
            .order_by("-created_at")
        )

    def create(self, request, *args, **kwargs):
        ser = self.get_serializer(data=request.data)
        ser.is_valid(raise_exception=True)
        intent = services.create_payment_intent(
            organization=request.organization,
            created_by=request.user,
            amount_cents=ser.validated_data["amount_cents"],
            currency=ser.validated_data.get("currency", "USD"),
            description=ser.validated_data.get("description", ""),
            customer_email=ser.validated_data.get("customer_email", ""),
            metadata=ser.validated_data.get("metadata", {}),
            idem_key=request.headers.get("Idempotency-Key", ""),
        )
        return Response(PaymentIntentSerializer(intent).data, status=status.HTTP_201_CREATED)


class PaymentIntentDetailView(generics.RetrieveAPIView):
    serializer_class = PaymentIntentSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = "id"

    def get_queryset(self):
        return PaymentIntent.objects.filter(organization=self.request.organization)


class PaymentIntentConfirmView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ChargeSerializer

    def post(self, request, id: str, *args, **kwargs):
        intent = (
            PaymentIntent.objects
            .filter(id=id, organization=request.organization)
            .first()
        )
        if not intent:
            from core.exceptions import NotFound
            raise NotFound("PaymentIntent not found")
        charge = services.confirm_payment_intent(intent)
        return Response(ChargeSerializer(charge).data, status=status.HTTP_201_CREATED)


class ChargeListView(generics.ListAPIView):
    serializer_class = ChargeSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Charge.objects.filter(organization=self.request.organization).order_by("-created_at")


class ChargeRefundView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = RefundSerializer

    def post(self, request, id: str, *args, **kwargs):
        charge = (
            Charge.objects
            .filter(id=id, organization=request.organization)
            .first()
        )
        if not charge:
            from core.exceptions import NotFound
            raise NotFound("Charge not found")
        ser = self.get_serializer(data=request.data)
        ser.is_valid(raise_exception=True)
        refund = services.refund_charge(
            charge,
            amount_cents=ser.validated_data.get("amount_cents"),
            reason=ser.validated_data.get("reason", ""),
        )
        return Response(RefundSerializer(refund).data, status=status.HTTP_201_CREATED)


class RefundListView(generics.ListAPIView):
    serializer_class = RefundSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Refund.objects.filter(organization=self.request.organization).order_by("-created_at")
