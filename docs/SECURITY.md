# Security — OWASP Top 10 mapping

> PayBridge is a learning project, but the security posture should
> match a real payment platform. This file maps every OWASP Top 10
> category to the specific code in this codebase that defends against
> it, and lists the assignment where each defense is taught.

## A01:2021 — Broken Access Control

**Defense:** `core.middleware.tenant` injects `request.organization`.
Every viewset uses `get_queryset()` that filters by it.

**Where you'll write it:** Week 2, Assignment 2 (`api_keys` auth class +
tenant filter).

**Tests:** `tests/api/test_cross_tenant_isolation.py` asserts that an
API key for org A cannot read org B's payment intents (expects 404,
not 403, to avoid leaking existence).

## A02:2021 — Cryptographic Failures

**Defense:**
- Passwords hashed with Django's default Argon2 hasher.
- API keys stored as SHA-256 hash + 12-char prefix; raw key never
  persisted.
- JWT signed with HS256 using `JWT_SIGNING_KEY` from env.
- Webhook payloads signed with HMAC-SHA256 using per-endpoint secret.

**Where you'll write it:** Week 2, Assignment 1 (API key hashing),
Week 4, Assignment 2 (webhook signing).

**Tests:** parametrized tests for "wrong key" / "wrong signature" /
"expired token".

## A03:2021 — Injection

**Defense:** All queries go through the Django ORM. No raw SQL anywhere.
A `ruff`/`bandit` rule flags `cursor.execute(...)` and `.raw(...)`.

**Lesson:** Week 1, in the DB layer discussion; reinforced in Week 3
when building complex filters.

## A04:2021 — Insecure Design

**Defense:** Explicit state machines for `PaymentIntent` and `Charge`
(defined in `apps.payments.state.py`). Invalid transitions raise
`InvalidStateTransition` (subclass of `DomainError`).

**Where you'll write it:** Week 3, Assignment 2.

**Tests:** state-machine matrix test asserts every illegal transition
raises.

## A05:2021 — Security Misconfiguration

**Defense:** Separate `dev` / `prod` settings. Prod disables:
- `DEBUG`
- browsable DRF UI (`REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"]`)
- admin unless explicitly enabled
- ALLOWED_HOSTS = env var

**Where you'll write it:** Week 1, Assignment 4 (settings split).

**Tests:** `tests/test_settings.py` asserts prod settings turn off
dev-only features.

## A06:2021 — Vulnerable & Outdated Components

**Defense:**
- `pip-audit` and `Safety` in CI Security workflow (`.github/workflows/security.yml`)
- Dependabot weekly PRs for `requirements/`
- Pinned versions in `requirements/*.txt`

**Where you'll set it up:** Week 1, Assignment 5 (CI).

## A07:2021 — Identification & Authentication Failures

**Defense:**
- JWT access tokens are short-lived (15 min by default).
- Refresh tokens rotate; old ones are blacklisted.
- API key revocation is immediate.
- Failed login throttling (django-axes) — to be added in Week 5.
- `IsAuthenticated` + `IsOrgMember` + `HasAPIKeyScope` chain.

**Where you'll write it:** Week 2.

## A08:2021 — Software & Data Integrity Failures

**Defense:**
- Webhook payloads are HMAC-SHA256 signed; receivers verify before
  processing.
- Dependency hashes locked in `requirements/*.txt`.
- `pip-audit` and `bandit` in CI.

**Where you'll write it:** Week 4, Assignment 2 (webhook signing).

## A09:2021 — Security Logging & Monitoring Failures

**Defense:** `apps.accounts.audit.AuditLog` model records every
state-changing request with actor, IP, user agent, payload hash,
response code. Sentry wired for unhandled exceptions.

**Where you'll write it:** Week 4 (audit middleware), Week 5 (Sentry
in prod).

## A10:2021 — Server-Side Request Forgery (SSRF)

**Defense:** Webhook delivery validates the endpoint URL is
HTTPS-only and points to a non-private IP range (use `ipaddress` to
reject 10.0.0.0/8, 127.0.0.0/8, 169.254.0.0/16, etc.).

**Where you'll write it:** Week 4, Assignment 1 (webhook registration).

---

## Other defenses to layer in later

- **Rate limiting** — DRF `UserRateThrottle` + `AnonRateThrottle` +
  per-API-key throttle. (Week 2)
- **CORS** — `django-cors-headers` with an allowlist. (Week 1)
- **CSP headers** — `django-csp` middleware. (Week 5)
- **Secrets management** — Fly.io secrets in prod, never in `.env`
  in version control. (Week 5)
- **Backup & recovery** — Fly Postgres automated backups, PITR. (Wk 5)
