from __future__ import annotations

from django.urls import path

from apps.dashboard import views

urlpatterns = [
    path("", views.org_list, name="dashboard-org-list"),
    path("<slug:org_slug>/", views.org_home, name="dashboard-org-home"),
    path("<slug:org_slug>/payments", views.payment_list_partial, name="dashboard-payments-partial"),
    path(
        "<slug:org_slug>/payments/<uuid:intent_id>/refund",
        views.refund_button,
        name="dashboard-payment-refund",
    ),
]
