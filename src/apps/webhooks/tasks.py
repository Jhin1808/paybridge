"""Celery tasks for webhook delivery.

Week 4, Assignment 4.3.
"""
from __future__ import annotations

import logging

import httpx
from celery import shared_task
from django.conf import settings
from django.utils import timezone

from apps.webhooks.models import WebhookDelivery
from apps.webhooks.signing import render_event_payload, sign_payload
from core.exceptions import WebhookDeliveryFailed

logger = logging.getLogger("paybridge.webhooks")


@shared_task(
    bind=True,
    autoretry_for=(WebhookDeliveryFailed,),
    retry_backoff=True,
    retry_backoff_max=60 * 5,
    retry_jitter=True,
    max_retries=settings.WEBHOOK_MAX_RETRIES,
)
def deliver_webhook(self, delivery_id: str) -> dict:
    """Deliver a single WebhookDelivery to its endpoint, with retry.

    Acceptance criteria:
    - Sign the payload with the endpoint's secret.
    - POST to the endpoint URL with the signature header.
    - 2xx -> mark SUCCEEDED + delivered_at; return summary.
    - 4xx (except 408/429) -> mark GIVEN_UP; do NOT retry (client error).
    - 5xx, 408, 429, network errors -> raise WebhookDeliveryFailed; Celery
      autoretries with exponential backoff.
    - After max_retries -> mark GIVEN_UP.
    """
    delivery = WebhookDelivery.objects.select_related("endpoint").get(id=delivery_id)
    delivery.attempts += 1
    delivery.last_attempt_at = timezone.now()

    body = render_event_payload(str(delivery.id), delivery.event_type, delivery.payload)
    signature = sign_payload(delivery.endpoint.secret, body)
    headers = {
        "Content-Type": "application/json",
        "User-Agent": settings.WEBHOOK_USER_AGENT,
        settings.WEBHOOK_SIGNATURE_HEADER: f"sha256={signature}",
        "X-PayBridge-Event": delivery.event_type,
        "X-PayBridge-Delivery": str(delivery.id),
    }

    # TODO(week-4, assignment 4.3): implement the HTTP delivery.
    #
    #   try:
    #       resp = httpx.post(
    #           delivery.endpoint.url,
    #           content=body,
    #           headers=headers,
    #           timeout=settings.WEBHOOK_TIMEOUT_SECONDS,
    #       )
    #   except httpx.HTTPError as exc:
    #       delivery.last_error = str(exc)
    #       delivery.status = WebhookDelivery.STATUS_FAILED
    #       delivery.save(update_fields=("attempts", "last_attempt_at", "last_error", "status"))
    #       raise WebhookDeliveryFailed(str(exc)) from exc
    #
    #   if 200 <= resp.status_code < 300:
    #       delivery.status = WebhookDelivery.STATUS_SUCCEEDED
    #       delivery.delivered_at = timezone.now()
    #       delivery.save(...)
    #       return {"id": str(delivery.id), "status": "succeeded", "attempts": delivery.attempts}
    #
    #   delivery.last_error = f"HTTP {resp.status_code}: {resp.text[:200]}"
    #   delivery.status = WebhookDelivery.STATUS_FAILED
    #   delivery.save(...)
    #   if 400 <= resp.status_code < 500 and resp.status_code not in (408, 429):
    #       delivery.status = WebhookDelivery.STATUS_GIVEN_UP
    #       delivery.save(...)
    #       return {"id": str(delivery.id), "status": "given_up", "attempts": delivery.attempts}
    #   raise WebhookDeliveryFailed(delivery.last_error)
    raise NotImplementedError("deliver_webhook — see assignment 4.3")
