from __future__ import annotations

from django.urls import path

from apps.payments.views import (
    PaymentIntentConfirmView,
    PaymentIntentDetailView,
    PaymentIntentListCreateView,
)

urlpatterns = [
    path("", PaymentIntentListCreateView.as_view(), name="payment-intent-list"),
    path("<uuid:id>", PaymentIntentDetailView.as_view(), name="payment-intent-detail"),
    path("<uuid:id>/confirm", PaymentIntentConfirmView.as_view(), name="payment-intent-confirm"),
]
