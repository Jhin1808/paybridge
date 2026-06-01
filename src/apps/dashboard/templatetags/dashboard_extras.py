"""Custom template tags for the dashboard."""
from __future__ import annotations

from django import template

register = template.Library()


@register.filter
def cents_to_dollars(cents: int | None) -> str:
    if cents is None:
        return "—"
    return f"${cents / 100:,.2f}"


@register.filter
def status_badge(status: str) -> str:
    """Map a status string to a Tailwind badge class."""
    return {
        "succeeded": "bg-emerald-100 text-emerald-800",
        "pending": "bg-amber-100 text-amber-800",
        "failed": "bg-rose-100 text-rose-800",
        "canceled": "bg-slate-100 text-slate-800",
        "requires_payment_method": "bg-amber-100 text-amber-800",
        "requires_confirmation": "bg-blue-100 text-blue-800",
        "requires_action": "bg-violet-100 text-violet-800",
    }.get(status, "bg-slate-100 text-slate-800")
