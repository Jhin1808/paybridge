from __future__ import annotations

from rest_framework import serializers

from apps.payments.models import Charge, PaymentIntent, Refund


class PaymentIntentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentIntent
        fields = (
            "id",
            "amount_cents",
            "currency",
            "description",
            "status",
            "customer_email",
            "metadata",
            "created_at",
            "updated_at",
            "confirmed_at",
        )
        read_only_fields = ("id", "status", "created_at", "updated_at", "confirmed_at")


class ChargeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Charge
        fields = ("id", "payment_intent", "amount_cents", "status", "created_at")
        read_only_fields = fields


class RefundSerializer(serializers.ModelSerializer):
    class Meta:
        model = Refund
        fields = ("id", "charge", "amount_cents", "reason", "status", "created_at")
        read_only_fields = ("id", "status", "created_at")
