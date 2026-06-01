from __future__ import annotations

from django.urls import path

from apps.payments.views import ChargeListView, ChargeRefundView

urlpatterns = [
    path("", ChargeListView.as_view(), name="charge-list"),
    path("<uuid:id>/refund", ChargeRefundView.as_view(), name="charge-refund"),
]
