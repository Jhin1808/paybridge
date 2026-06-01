# Commit Strategy & Weekly Roadmap

> This is the heart of the project. Work through it in order. Each
> "Assignment" is a TODO marker in the codebase with the same number.

## Branch & release naming

| Week | Branch | PR title | Tag |
|---|---|---|---|
| 1 | `week-1-foundation` | `feat: foundation, Docker, CI` | `v0.1.0` |
| 2 | `week-2-auth` | `feat: JWT + API keys + multi-tenancy` | `v0.2.0` |
| 3 | `week-3-payments` | `feat: payments + idempotency` | `v0.3.0` |
| 4 | `week-4-async` | `feat: ledger + webhooks + dashboard` | `v0.4.0` |
| 5 | `week-5-quality` | `feat: QA suite + deploy` | `v1.0.0` |

## Commit conventions (Conventional Commits)

```
<type>(<scope>): <short summary in imperative, lowercase, no period>

<body explaining the why, wrapped at 72 chars>

<footer>
```

Types: `feat`, `fix`, `chore`, `docs`, `test`, `refactor`, `perf`, `ci`.

---

## Week 1 — Foundation & Tooling

**Goal:** A green CI pipeline on `main` that runs lint + test + a
Docker build. Nothing app-specific yet.

**Assignments:**

- **1.1 — Repo init & .gitignore** (DONE in scaffold)
- **1.2 — Dockerfile** (DONE in scaffold — review and add comments)
- **1.3 — Docker Compose**
  - File: `docker-compose.yml` (scaffolded, review and adjust healthchecks)
  - Commits:
    1. `chore(docker): add healthchecks to db and redis services`
    2. `chore(docker): wire celery_worker and celery_beat`
- **1.4 — Settings split**
  - Files: `src/config/settings/{base,dev,prod}.py` (scaffolded)
  - Your job: implement the actual differences in `dev.py` and `prod.py`
    (DEBUG, ALLOWED_HOSTS, CORS, logging, sentry init).
  - Commits:
    1. `feat(settings): enable Django Debug Toolbar in dev only`
    2. `feat(settings): harden prod (no DEBUG, env-only secrets)`
- **1.5 — CI pipeline**
  - File: `.github/workflows/ci.yml` (scaffolded)
  - Your job: customize matrix, caching, and add a README badge.
  - Commits:
    1. `ci: add Postgres and Redis service containers`
    2. `ci: cache pip and add coverage upload`
- **1.6 — Pre-commit + secrets baseline**
  - Commits:
    1. `chore: enable pre-commit hooks`
    2. `chore: add detect-secrets baseline`
- **1.7 — First Django app skeleton**
  - `python manage.py startapp accounts` (or hand-write it)
  - Commits:
    1. `chore(accounts): create accounts app skeleton`
- **PR**: `feat: foundation, Docker, CI`
- **Tag**: `v0.1.0`
- **Reflection**: Write the Week 1 entry in `docs/LEARNING_LOG.md`.

**Debugging exercise (intentional bug):**
- The scaffolded `Dockerfile` has a missing `--no-install-recommends`
  cleanup on one line. Find it. (Hint: look at the `dev` stage.)

---

## Week 2 — Auth, Multi-tenancy & API Keys

**Goal:** A user can sign up, create an organization, and generate an
API key that authenticates them to a protected endpoint.

**Assignments:**

- **2.1 — Custom User model**
  - File: `src/apps/accounts/models.py`
  - Commits:
    1. `feat(accounts): add custom User model with email login`
    2. `chore(accounts): generate initial migration`
- **2.2 — Organization + Membership**
  - Commits:
    1. `feat(accounts): add Organization and Membership models`
    2. `feat(accounts): add manager helpers for current org`
- **2.3 — JWT auth (SimpleJWT)**
  - Commits:
    1. `feat(auth): wire SimpleJWT with rotation and blacklisting`
    2. `test(auth): cover login, refresh, logout flows`
- **2.4 — API Key model + hashing**
  - File: `src/apps/api_keys/models.py` (you implement the hash function)
  - Commits:
    1. `feat(api-keys): add APIKey model with prefix + hash storage`
    2. `feat(api-keys): implement raw key generation and hashing`
    3. `test(api-keys): parametrized auth tests (valid, revoked, wrong-prefix)`
- **2.5 — DRF authentication class**
  - File: `src/apps/api_keys/authentication.py` (you implement)
  - Commits:
    1. `feat(api-keys): implement Bearer authentication class`
- **2.6 — Tenant middleware**
  - File: `src/core/middleware/tenant.py` (you implement)
  - Commits:
    1. `feat(core): inject request.organization for authenticated requests`
- **2.7 — Security doc**
  - Update `docs/SECURITY.md` with the specific code references.
  - Commit: `docs(security): link A01, A02, A07 to specific files`

**PR:** `feat: JWT + API keys + multi-tenancy`
**Tag:** `v0.2.0`

**Debugging exercise:**
- A test is planted that uses `time.sleep(0.01)` to check API key
  timing-attack resistance. Your fix must use `hmac.compare_digest`.

---

## Week 3 — Payments & Idempotency

**Goal:** A merchant can create a `PaymentIntent`, confirm it, see
the resulting `Charge`, and request a `Refund`. Duplicate requests
return the cached response.

**Assignments:**

- **3.1 — PaymentIntent + state machine**
  - File: `src/apps/payments/state.py` (you implement transitions)
  - Commits:
    1. `feat(payments): add PaymentIntent model with cents IntegerField`
    2. `feat(payments): implement explicit state machine`
- **3.2 — Charge + Refund**
  - Commits:
    1. `feat(payments): add Charge model`
    2. `feat(payments): add Refund model`
- **3.3 — Endpoints**
  - Commits:
    1. `feat(payments): add /payment_intents create + list`
    2. `feat(payments): add confirm endpoint`
    3. `feat(payments): add refund endpoint`
- **3.4 — Idempotency middleware**
  - File: `src/core/middleware/idempotency.py` (you implement)
  - Commits:
    1. `feat(core): add IdempotencyMiddleware with Redis backing`
    2. `test(payments): replay returns same response`
- **3.5 — Money value object**
  - File: `src/apps/payments/values.py` (you implement)
  - Commits:
    1. `feat(payments): add Money value object (Decimal + currency)`
    2. `test(payments): assert arithmetic never uses float`
- **3.6 — Debug toolbar N+1**
  - Use Django Debug Toolbar to find a real N+1 in the dashboard list
    and fix with `select_related` / `prefetch_related`.
  - Commit: `perf(payments): fix N+1 in PaymentIntent list view`

**PR:** `feat: payments + idempotency`
**Tag:** `v0.3.0`

**Debugging exercise:**
- An intentional race condition test (two threads create the same
  intent with the same idempotency key). Use Redis `SETNX` to win the
  race exactly once.

---

## Week 4 — Ledger, Webhooks & HTMX Dashboard

**Goal:** Every charge writes a balanced double-entry ledger row.
Successful charges trigger signed webhook deliveries. A merchant
dashboard in HTMX shows the data live.

**Assignments:**

- **4.1 — Ledger model + posting**
  - Files: `src/apps/ledger/{models,services}.py` (you implement)
  - Commits:
    1. `feat(ledger): add LedgerEntry model`
    2. `feat(ledger): implement atomic double-entry posting`
    3. `test(ledger): assert total debits == total credits per charge`
- **4.2 — Webhook registration + signing**
  - Commits:
    1. `feat(webhooks): add WebhookEndpoint and WebhookDelivery models`
    2. `feat(webhooks): add SSRF-safe URL validation on registration`
    3. `feat(webhooks): implement HMAC-SHA256 signing helper`
- **4.3 — Celery delivery task**
  - File: `src/apps/webhooks/tasks.py` (you implement)
  - Commits:
    1. `feat(webhooks): add deliver_webhook Celery task`
    2. `feat(webhooks): exponential backoff with autoretry`
- **4.4 — Signals wire payment → webhook**
  - Commits:
    1. `feat(webhooks): enqueue delivery on payment state change`
- **4.5 — HTMX dashboard**
  - Files: `src/templates/dashboard/*`, `src/apps/dashboard/views.py`
  - Commits:
    1. `feat(dashboard): org switcher with hx-get`
    2. `feat(dashboard): payment list with live updates`
    3. `feat(dashboard): refund button with hx-post and confirmation`
- **4.6 — Audit log middleware**
  - File: `src/core/middleware/audit.py` (you implement)
  - Commits:
    1. `feat(core): add AuditLogMiddleware`

**PR:** `feat: ledger + webhooks + dashboard`
**Tag:** `v0.4.0`

**Debugging exercise:**
- Force a webhook delivery to fail (point endpoint at an invalid URL).
  Watch Celery retry 5 times. Read the Sentry trace. Verify the audit
  log captured the failure.

---

## Week 5 — QA Suite, Security & Deploy

**Goal:** Production-grade test coverage, security scans in CI, a
live Fly.io URL, and a polished README.

**Assignments:**

- **5.1 — Integration tests**
  - Commits:
    1. `test(payments): end-to-end intent → charge → refund`
    2. `test(api-keys): cross-tenant isolation returns 404`
- **5.2 — Playwright E2E**
  - File: `e2e/tests/test_dashboard.py` (you implement)
  - Commits:
    1. `e2e: add Playwright config and conftest`
    2. `e2e: test signup → org → key → payment → dashboard`
    3. `e2e: test refund flow with confirmation modal`
- **5.3 — Security workflow**
  - File: `.github/workflows/security.yml` (scaffolded, review)
  - Commits:
    1. `ci: ensure security workflow blocks merge on HIGH vulns`
- **5.4 — Coverage gate**
  - Commit: `ci: fail build if coverage < 85%`
- **5.5 — Fly.io deploy**
  - File: `fly.toml` (scaffolded)
  - Commits:
    1. `chore(deploy): configure Fly.io with Seattle region`
    2. `chore(deploy): set release command for migrations`
    3. `docs: add DEPLOY.md with step-by-step`
  - Then actually `fly deploy` and document what broke.
- **5.6 — README polish**
  - Commit: `docs: update README with architecture, demo, badges`
- **5.7 — Post-mortem writeup**
  - File: `docs/POSTMORTEMS/week-N-<bug>.md` for one bug you hit.
  - Commit: `docs: add post-mortem for <bug name>`

**PR:** `feat: QA suite + deploy`
**Tag:** `v1.0.0`

**Debugging exercise:**
- The `fly deploy` will fail in at least 2 ways. Document each one
  with trace → hypothesis → fix, in your PR description and the
  post-mortem file.

---

## Tracking your progress publicly

- Use GitHub Issues with the `week-N` label for each assignment.
- Move them across your Project Board (Backlog → In Progress → In Review → Done).
- Reference issues in commits: `feat(payments): ... (closes #14)`.
- Tag each week's release: `git tag -a v0.3.0 -m "Week 3 done"`.
- Pin the repo to your GitHub profile.
- Add topics: `python`, `django`, `payments`, `api`, `docker`, `ci`,
  `testing`, `learning`.
