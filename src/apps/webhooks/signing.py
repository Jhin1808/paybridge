"""HMAC signing + URL validation for webhooks.

Week 4, Assignments 4.2 and 4.3.
"""
from __future__ import annotations

import hashlib
import hmac
import ipaddress
import json
from urllib.parse import urlparse

from core.exceptions import ValidationFailed


def sign_payload(secret: str, payload: str) -> str:
    """Return the HMAC-SHA256 hex digest of `payload` with `secret`.

    Recruiter signal: this is the exact algorithm Stripe uses
    (Stripe-Signature header = t=<ts>,v1=<sig>). The format here is
    simpler for the learning project.
    """
    return hmac.new(
        secret.encode("utf-8"),
        payload.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def validate_endpoint_url(url: str) -> None:
    """Reject URLs that could enable SSRF (OWASP A10).

    Disallow:
    - Non-HTTPS schemes
    - Loopback, private, link-local, multicast addresses
    - file://, gopher://, etc.
    """
    parsed = urlparse(url)
    if parsed.scheme != "https":
        raise ValidationFailed("Webhook URL must be HTTPS", details={"scheme": parsed.scheme})
    host = parsed.hostname
    if not host:
        raise ValidationFailed("Webhook URL is missing a host")
    try:
        # If it's an IP literal, check it directly.
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved:
            raise ValidationFailed("Webhook URL points to a non-public address")
    except ValueError:
        # Not an IP literal — assume it's a DNS name. A real production
        # system would resolve and re-check. We do best-effort here.
        return


def render_event_payload(delivery_id: str, event_type: str, data: dict) -> str:
    """Serialize an event for delivery. The body is what gets signed."""
    return json.dumps(
        {"id": delivery_id, "type": event_type, "data": data},
        separators=(",", ":"),
        sort_keys=True,
    )
