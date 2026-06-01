# Debugging Playbook

> A field guide to the most common bugs you will hit in this project,
> and the systematic approach to finding them. Update this file every
> time you solve a new class of bug.

## The loop (use it for *every* bug)

```
1.  Reproduce.  Get the failure on demand. Without a repro, you cannot
                verify a fix.
2.  Localize.   Where in the code? Network? DB? Celery? Browser?
3.  Hypothesize. Write down 1-3 candidate root causes.
4.  Experiment.  Change one variable at a time. Read the result.
5.  Confirm.    Run the failing test, then the full suite.
6.  Reflect.    Add an entry to docs/LEARNING_LOG.md and a regression
                test.
```

## Tools, in order of how often you'll reach for them

### 1. `breakpoint()` + `pdb`

Drop a breakpoint anywhere:

```python
def create_payment_intent(...):
    intent = PaymentIntent(...)
    breakpoint()  # drops into pdb
    intent.save()
    return intent
```

Useful pdb commands:

- `p expr`         print expression
- `pp expr`        pretty-print
- `l`              list 11 lines around current
- `n`              next line (step over)
- `s`              step into
- `c`              continue until next breakpoint
- `w`              where (call stack)
- `u` / `d`        up / down the stack
- `!stmt`          run a one-off statement
- `h`              help

Post-mortem after a crash:

```bash
pytest --pdb tests/.../test_x.py::test_y
```

### 2. `docker compose logs -f web`

```bash
docker compose logs -f web           # tail logs
docker compose logs --tail=200 web   # last 200 lines
docker compose exec web bash        # shell into the container
```

Common errors and where to look:

| Symptom | Where |
|---|---|
| `ModuleNotFoundError: No module named 'apps'` | `PYTHONPATH` is wrong, or `src/` not on path |
| `django.db.utils.OperationalError: connection to server ...` | Postgres not ready; check `db` container health |
| `KeyError: 'POSTGRES_PASSWORD'` | `.env` not loaded into compose; check `env_file:` |
| `redis.exceptions.ConnectionError` | Redis container not started |
| `Sentry is not configured` | DSN missing — non-fatal but check `SENTRY_DSN` |

### 3. Django Debug Toolbar

Already wired in `dev.py` settings. Hit any `/dashboard/...` page and
a sidebar appears on the right. It shows:

- SQL queries (with EXPLAIN)
- Templates rendered
- Signals fired
- Cache hits/misses
- Request/response headers

**Most useful for:** N+1 query detection in `payments/services.py`.

### 4. Sentry (local mode optional, prod mandatory)

```python
# config/settings/dev.py
import sentry_sdk
sentry_sdk.init(dsn=None)  # no-op if no DSN
```

To get a real local Sentry, run `sentry-self-hosted` via Docker. For
the learning project, leave the DSN empty and just observe the
log output.

### 5. The browser DevTools network tab (HTMX debugging)

HTMX is just HTTP, but the AJAX requests are easy to miss:

1. Open DevTools → Network → filter XHR/Fetch.
2. Click a refund button on the dashboard.
3. Inspect the request: headers, body, response status, response body.
4. HTMX error toasts in the corner: read them.

### 6. Celery

```bash
docker compose logs -f celery_worker
docker compose exec web celery -A config inspect active   # live tasks
docker compose exec web celery -A config flower            # web UI
```

### 7. SQL EXPLAIN

```python
from django.db import connection
from django.test.utils import CaptureQueriesContext

with CaptureQueriesContext(connection) as ctx:
    list(PaymentIntent.objects.all())
for q in ctx.captured_queries:
    print(q["sql"], q["time"])
```

Or use `django.db.connection.queries` after `DEBUG=True`.

## Symptom → cause cheatsheet (the bugs you will actually hit)

| Symptom | First thing to check |
|---|---|
| `IntegrityError: duplicate key value violates unique constraint` | You forgot to scope a query to `request.organization` — cross-tenant insert? Or idempotency key collision? |
| `TransactionManagementError: ... inside atomic block` | Nested `atomic()` without savepoint, or signal triggering a write in a finished transaction |
| `ObjectDoesNotExist` in a service | Tenant filter dropped your object; check `get_queryset` |
| `401 Unauthorized` on an API request | API key prefix doesn't match stored prefix; check `prefix` field population |
| `403 Forbidden` | `IsOrgMember` failed — user is not a member of the org in the URL |
| Webhook delivery stuck in "pending" | Celery worker down, or broker URL wrong |
| HTMX swap replaces wrong element | `hx-target` is wrong, or `id` is duplicated in template |
| `mypy: Incompatible types in assignment` | You returned `None` from a function annotated as `-> Model` |
| `bandit: B105 hardcoded password string` | You put a secret in code; use env vars |
| `pip-audit: django@X.Y.Z has known vuln` | Pin a newer version, run `pip install -U django`, regenerate lockfile |

## When all else fails

```bash
docker compose down -v
docker compose up --build
```

This is the "turn it off and on again" of Docker. It is the right move
roughly 20% of the time, and the wrong move the other 80%. Always log
what you tried first.

## Debugging exercise template

Every assignment comes with one. The pattern is:

1. I have planted a bug in the code at `<file>:<line>`.
2. The test `<path>` should fail.
3. Use the tools above to find it. **Do not** read the source first.
4. Once found, write the root cause + fix into your PR description
   and into `docs/LEARNING_LOG.md`.
