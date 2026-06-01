#!/usr/bin/env bash
# =============================================================================
# PayBridge — Seed a development database with demo data
# Creates: 1 superuser, 1 organization, 1 API key, 3 customers, 5 payments.
# Usage:   docker compose exec web bash scripts/seed-db.sh
# =============================================================================
set -euo pipefail

cd /app

python manage.py shell <<'PY'
import os, secrets, django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
django.setup()

from apps.accounts.models import User, Organization, Membership
from apps.api_keys.models import APIKey
from apps.payments.models import PaymentIntent, Charge
from decimal import Decimal

print("==> Seeding demo data")

# Superuser
admin, _ = User.objects.get_or_create(
    email="admin@paybridge.dev",
    defaults={"is_staff": True, "is_superuser": True, "is_active": True},
)
admin.set_password("admin")
admin.save()
print(f"  superuser: {admin.email} / admin")

# Org + owner membership
org, _ = Organization.objects.get_or_create(slug="demo-org", defaults={"name": "Demo Co."})
Membership.objects.get_or_create(user=admin, organization=org, defaults={"role": "owner"})

# API key
raw_key = f"sk_test_{secrets.token_urlsafe(24)}"
APIKey.objects.create(
    organization=org,
    name="Demo dashboard key",
    hashed_key=APIKey.hash(raw_key),
    prefix=raw_key[:12],
    created_by=admin,
)
print(f"  api key (save this, only shown once): {raw_key}")

# Customers and payments
for i in range(1, 6):
    intent = PaymentIntent.objects.create(
        organization=org,
        amount_cents=1000 * i,
        currency="USD",
        description=f"Demo payment #{i}",
        status="succeeded",
        created_by=admin,
    )
    Charge.objects.create(
        organization=org,
        payment_intent=intent,
        amount_cents=intent.amount_cents,
        status="succeeded",
    )
print(f"  5 payments created")
print("==> Done. Log in at http://localhost:8000/admin/ with admin/admin")
PY
