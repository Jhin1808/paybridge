# PayBridge Architecture

> A learning-first, production-shaped architecture for a multi-tenant
> payment API.

## High-level diagram

```
                                  ┌────────────────────────────┐
                                  │        Browser (HTMX)      │
                                  │   Merchant dashboard UI    │
                                  └─────────────┬──────────────┘
                                                │ HTML / HTMX
                                                ▼
┌──────────────┐    HTTPS    ┌─────────────────────────────────────┐
│  Merchant    │ ──────────▶ │  Django 5 + DRF                    │
│  server /   │   API key    │  ───────────────────────────      │
│  mobile app │              │  /api/v1/...    /dashboard/...     │
└──────────────┘              └─────────┬─────────────────────────┘
                                        │
                       ┌────────────────┼─────────────────┐
                       ▼                ▼                 ▼
                ┌─────────────┐  ┌────────────┐  ┌────────────────┐
                │  PostgreSQL │  │   Redis    │  │  Celery worker │
                │  (Django    │  │  (cache +  │  │  (webhook      │
                │   ORM)      │  │   broker)  │  │   delivery)    │
                └─────────────┘  └────────────┘  └────────┬───────┘
                                                          │
                                                          ▼
                                                   ┌──────────────┐
                                                   │  Webhook     │
                                                   │  consumer    │
                                                   │  (signed)    │
                                                   └──────────────┘
```

## Apps (module map)

| App | Responsibility | Public surface |
|---|---|---|
| `accounts` | User, Organization, Membership, RBAC | `POST /api/v1/auth/...` |
| `api_keys` | API key issuance, hashing, auth | `Authorization: Bearer sk_...` |
| `payments` | PaymentIntent, Charge, Refund | `POST /api/v1/payment_intents/...` |
| `ledger` | Double-entry ledger, atomic balance | internal API only |
| `webhooks` | WebhookEndpoint, WebhookDelivery, HMAC signing | `POST /api/v1/webhook_endpoints` |
| `dashboard` | HTMX views for merchants | `/dashboard/...` |

## Cross-cutting modules (`src/core/`)

- `exceptions.py` — domain exception hierarchy
- `permissions.py` — DRF permission classes (`IsOrgMember`, `HasAPIKeyScope`)
- `throttling.py` — DRF throttle classes (anon, user, API-key)
- `middleware/idempotency.py` — Idempotency-Key cache lookup
- `middleware/audit.py` — append every state-changing request to audit log

## Request lifecycle (create payment intent)

```
1.  HTTPS request →  Nginx / Fly proxy
2.  Django middleware:
      • IdempotencyMiddleware  (cache lookup by Idempotency-Key)
      • AuditMiddleware        (start audit record)
      • Authentication         (SimpleJWT OR APIKey auth class)
      • TenantFilterMiddleware (set request.organization)
3.  DRF view: PaymentIntentCreateView
4.  Permission: IsOrgMember + HasAPIKeyScope("payments:write")
5.  Throttle: UserRateThrottle (300/min)
6.  Serializer validation
7.  Service: apps.payments.services.create_payment_intent(...)
8.  ORM: PaymentIntent.objects.create(...)
9.  Signals: post_save → enqueue Celery task for webhook
10. Celery worker: deliver_webhook(endpoint, payload, signature)
11. Response: 201 Created with PaymentIntent JSON
12. AuditMiddleware: persist audit row
13. IdempotencyMiddleware: store (key → response) in Redis
```

## Data model (simplified)

```
Organization ──< Membership >── User
     │
     ├──< APIKey
     │
     ├──< PaymentIntent ──< Charge ──< Refund
     │           │
     │           └──< LedgerEntry (×2 per charge)
     │
     ├──< WebhookEndpoint ──< WebhookDelivery
     │
     └──< AuditLog
```

## Money handling

- **All amounts are stored in minor units (cents) as `IntegerField`.**
- A `Decimal` value object (`apps.payments.values.Money`) wraps amount
  and currency for arithmetic and display.
- **Never** use `float` for money. Tests assert this.

## Multi-tenancy

- Every tenant-scoped model has `organization = ForeignKey(...)`.
- `core.middleware.tenant` injects `request.organization` from the auth
  principal.
- All viewset `get_queryset()` calls use `request.organization` as a
  filter — never trust client input.
- A `TenantFilter` test factory helper builds objects for a specific
  org; cross-org access tests assert 404, not 403 (to avoid leaking
  existence).

## Auth (defense in depth)

1. **JWT** for end-user browser sessions (rotated refresh tokens).
2. **API keys** for service-to-service: raw key shown once, only the
   SHA-256 hash + last-4 prefix are stored.
3. **Permissions** layered: auth → org membership → scope.
4. **Throttling** per user / per IP / per API key.
5. **Audit log** on every state change.

## Async & reliability

- **Idempotency**: any mutating endpoint accepts an `Idempotency-Key`
  header. First request stores the response in Redis (24h TTL). Replays
  return the stored response.
- **Webhooks**: dispatched via Celery with exponential backoff
  (`2, 4, 8, 16, 32` seconds, up to 5 attempts). Payloads are
  HMAC-SHA256 signed with the endpoint's secret.
- **Observability**: Sentry catches unhandled exceptions, OpenTelemetry
  emits traces, Django Debug Toolbar lights up locally.

## Deployment topology (Fly.io)

- `web` (Django + gunicorn)
- `celery_worker`
- `celery_beat` (future: scheduled webhook redelivery)
- Fly Postgres (managed, 1 GB free)
- Fly Redis (Upstash, free tier) — alternative: sidecar redis

## Why this shape

This is intentionally close to what real FinTech teams ship:

- **Stripe**: API keys, idempotency, signed webhooks, ledger
- **Brex / Ramp**: multi-tenant org isolation, RBAC
- **Adyen**: double-entry ledger, money as integer minor units
- **Plaid**: webhook reliability with retries
