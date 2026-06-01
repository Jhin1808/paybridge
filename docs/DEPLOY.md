# Deployment Guide (Fly.io, Seattle region)

> Production deploy of PayBridge to Fly.io. The free tier is enough
> for the learning project.

## Prerequisites

- A Fly.io account (https://fly.io/app/sign-up)
- `flyctl` installed (https://fly.io/docs/hands-on/install-flyctl/)
- A registered payment card on Fly (free tier still requires it for
  abuse prevention — they won't charge you)

## One-time setup

```bash
fly auth signup            # or: fly auth login
fly launch --copy-config   # uses our fly.toml, deploys to 'sea' region
```

The `fly launch` command will:

- Create the app `paybridge` in `sea` (Seattle) region
- Set up a `fly.toml` (we already provided one)
- Deploy your first build (which will fail — read on)

## Set secrets

```bash
fly secrets set \
  DJANGO_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(50))')" \
  JWT_SIGNING_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(50))')" \
  DJANGO_ALLOWED_HOSTS="paybridge.fly.dev" \
  DJANGO_DEBUG="False"
```

## Provision Postgres

```bash
fly postgres create --name paybridge-db --region sea
fly postgres attach paybridge-db
```

This sets `DATABASE_URL` automatically.

## Provision Redis (optional — for Celery)

Fly's free Redis is via Upstash:

```bash
fly redis create --name paybridge-redis
```

Then set `REDIS_URL` and `CELERY_BROKER_URL` from the output.

## Deploy

```bash
fly deploy
```

The `release_command` in `fly.toml` runs migrations + `collectstatic`
on every deploy. Watch the output:

```bash
fly logs
```

## Common failures & fixes (the debugging exercise for Week 5)

| Failure | Cause | Fix |
|---|---|---|
| `release_command` exits 1 | Migration failed | `fly ssh console` → `python manage.py migrate` |
| `DisallowedHost` | `ALLOWED_HOSTS` missing your domain | `fly secrets set DJANGO_ALLOWED_HOSTS=paybridge.fly.dev` |
| `Connection refused` Postgres | Not attached | `fly postgres attach paybridge-db` |
| `500` on every request | Secret not set | `fly secrets list` to audit |
| `Static files 404` | Forgot `collectstatic` | Already in `release_command`; check it ran |

## Health check

Visit `https://paybridge.fly.dev/health/`. Should return `{"status": "ok"}`.

## Tearing down (free tier safety)

```bash
fly apps destroy paybridge
fly postgres destroy paybridge-db
fly redis destroy paybridge-redis
```

## When you outgrow free tier

- Upgrade to the `$5/mo` plan: 3 shared VMs, 3 GB persistent volume.
- Move secrets to 1Password Connect or Doppler.
- Add a CDN in front (Fly's built-in is fine for most cases).
