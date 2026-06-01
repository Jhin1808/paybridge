"""HTMX dashboard views.

Week 4, Assignment 4.5.

Endpoints:
- /dashboard/                       — landing page (org list)
- /dashboard/<org_slug>/            — org home
- /dashboard/<org_slug>/payments    — payment list (partial swap target)
- /dashboard/<org_slug>/payments/<id>/refund  — refund button target
"""
from __future__ import annotations

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.views.decorators.http import require_http_methods

from apps.accounts.models import Membership, Organization
from apps.payments import services
from apps.payments.models import PaymentIntent


@login_required
def org_list(request):
    orgs = (
        Organization.objects
        .filter(memberships__user=request.user)
        .distinct()
        .order_by("name")
    )
    return render(request, "dashboard/org_list.html", {"orgs": orgs})


@login_required
def org_home(request, org_slug: str):
    org = get_object_or_404(Organization, slug=org_slug, memberships__user=request.user)
    intents = (
        PaymentIntent.objects
        .filter(organization=org)
        .select_related("organization")
        .order_by("-created_at")[:20]
    )
    return render(request, "dashboard/org_home.html", {"org": org, "intents": intents})


@login_required
def payment_list_partial(request, org_slug: str):
    """HTMX swap target: returns just the table body."""
    org = get_object_or_404(Organization, slug=org_slug, memberships__user=request.user)
    status_filter = request.GET.get("status", "")
    qs = PaymentIntent.objects.filter(organization=org).order_by("-created_at")
    if status_filter:
        qs = qs.filter(status=status_filter)
    intents = qs[:50]
    return render(
        request,
        "dashboard/partials/payment_rows.html",
        {"intents": intents, "org": org},
    )


@require_http_methods(["POST"])
@login_required
def refund_button(request, org_slug: str, intent_id: str):
    """HTMX refund button — POSTed to, returns the updated row."""
    org = get_object_or_404(Organization, slug=org_slug, memberships__user=request.user)
    intent = get_object_or_404(PaymentIntent, id=intent_id, organization=org)
    # Only the first charge (one charge per intent in this simple model)
    charge = intent.charges.filter(status="succeeded").first()
    if not charge:
        return HttpResponse(
            render_to_string(
                "dashboard/partials/refund_error.html",
                {"message": "No successful charge to refund", "org": org, "intent": intent},
                request=request,
            ),
            status=400,
        )
    services.refund_charge(charge, reason="dashboard refund")
    return render(
        request,
        "dashboard/partials/payment_rows.html",
        {"intents": [intent], "org": org},
    )
