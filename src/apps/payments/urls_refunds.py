from __future__ import annotations

from django.urls import path

from apps.payments.views import RefundListView

urlpatterns = [
    path("", RefundListView.as_view(), name="refund-list"),
]
