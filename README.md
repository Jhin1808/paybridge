# PayBridge

> A Stripe-style multi-tenant payment API platform, built as a 5-week
> hands-on learning sprint for Python + Django + full-stack engineering.

> **🚧 Under construction.** This README is updated weekly. The progress
> table at the bottom shows where we are. See
> [`docs/COMMIT_STRATEGY.md`](docs/COMMIT_STRATEGY.md) for the full plan.

[![CI](https://github.com/<your-username>/paybridge/actions/workflows/ci.yml/badge.svg)](https://github.com/<your-username>/paybridge/actions/workflows/ci.yml)
[![Security](https://github.com/<your-username>/paybridge/actions/workflows/security.yml/badge.svg)](https://github.com/<your-username>/paybridge/actions/workflows/security.yml)
[![codecov](https://codecov.io/gh/<your-username>/paybridge/branch/main/graph/badge.svg)](https://codecov.io/gh/<your-username>/paybridge)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)

## Why this project exists

I built this to learn and demonstrate the full skill set a Seattle-area
FinTech / API platform team is hiring for: Python, Django, REST APIs,
Postgres, Redis, Celery, Docker, GitHub Actions, secure auth, idempotency
patterns, double-entry ledger, signed webhooks, full QA automation, and
cloud deploy.

## What it does (eventually)

PayBridge lets a merchant:

1. Sign up and create an organization.
2. Generate a Stripe-style API key (`sk_test_...` / `sk_live_...`).
3. Authenticate against the REST API with that key.
4. Create payment intents, confirm them, refund charges.
5. Receive signed webhooks for every state transition.
6. Watch all of it on an HTMX dashboard.
7. Inspect a double-entry ledger that always balances.

## Tech stack

| Layer | Tool |
|---|---|
| Language | Python 3.12 |
| Framework | Django 5 + Django REST Framework |
| Database | PostgreSQL 16 |
| Cache / broker | Redis 7 |
| Async tasks | Celery 5 |
| Auth | SimpleJWT + custom API Key auth |
| Frontend | HTMX 2 + Tailwind (CDN) |
| Containers | Docker + Docker Compose |
| CI/CD | GitHub Actions |
| Tests | pytest, pytest-django, factory_boy, Playwright |
| Security | Bandit, Safety, pip-audit, Trivy, gitleaks |
| Quality | Ruff, mypy --strict, pre-commit |
| Observability | Sentry, OpenTelemetry |
| Deploy | Fly.io (Seattle region `sea`) |

## Architecture

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the full diagram
and module map.

```
┌────────────┐    HTTPS    ┌─────────────────┐
│  Merchant  │ ──────────▶ │  Django + DRF   │
│   (HTTP)   │             │  (PayBridge API)│
└────────────┘             └─────────────────┘
                                   │
                       ┌───────────┼───────────┐
                       ▼           ▼           ▼
                  ┌────────┐  ┌────────┐  ┌────────┐
                  │Postgres│  │ Redis  │  │ Celery │
                  └────────┘  └────────┘  └────────┘
                                                 │
                                                 ▼
                                          ┌───────────┐
                                          │ Webhook   │
                                          │ consumer  │
                                          └───────────┘
```

## Quick start

```bash
git clone https://github.com/<your-username>/paybridge
cd paybridge
cp .env.example .env
docker compose up --build
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
docker compose exec web bash scripts/seed-db.sh
```

App: http://localhost:8000
Admin: http://localhost:8000/admin/

## Running tests

```bash
# Unit + integration
docker compose exec web pytest

# E2E (Playwright)
docker compose exec web pytest e2e/

# With coverage
docker compose exec web pytest --cov --cov-report=term-missing

# Security scans
docker compose exec web bandit -c .bandit -r src/
docker compose exec web pip-audit -r requirements/base.txt
```

## Project layout

```
paybridge/
├── docs/                   # All learning documentation lives here
├── src/
│   ├── config/             # Django project: settings, urls, celery, wsgi
│   ├── apps/
│   │   ├── accounts/       # User, Organization, Membership
│   │   ├── api_keys/       # API Key model + auth class
│   │   ├── payments/       # PaymentIntent, Charge, Refund
│   │   ├── ledger/         # Double-entry ledger
│   │   ├── webhooks/       # WebhookEndpoint, WebhookDelivery
│   │   └── dashboard/      # HTMX merchant UI
│   ├── core/               # exceptions, permissions, middleware
│   └── templates/          # HTMX templates
├── e2e/                    # Playwright tests
├── scripts/                # init-repo, setup-github, seed-db
└── .github/                # workflows, templates, labels
```

## Learning log

Every week I write a reflection in [`docs/LEARNING_LOG.md`](docs/LEARNING_LOG.md):
what I built, what I learned, and what broke.

## Security

See [`docs/SECURITY.md`](docs/SECURITY.md) for the OWASP Top 10 mapping
to this codebase and [`SECURITY.md`](SECURITY.md) for how to report a
vulnerability.

## Progress

| Week | Theme | Status | Tag |
|------|-------|--------|-----|
| 1 | Foundation, Docker, CI | ⬜ Not started | — |
| 2 | Auth, Multi-tenancy, API Keys | ⬜ Not started | — |
| 3 | Payments, Idempotency | ⬜ Not started | — |
| 4 | Ledger, Webhooks, Dashboard | ⬜ Not started | — |
| 5 | QA Suite, Security, Deploy | ⬜ Not started | — |

## License

MIT — see [`LICENSE`](LICENSE).
