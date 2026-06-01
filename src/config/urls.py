"""PayBridge URL configuration.

Routes:
- /admin/         Django admin
- /api/v1/...     REST API
- /dashboard/...  HTMX merchant UI
- /health/        Liveness probe
- /__debug__/     Django Debug Toolbar (dev only)
"""
from __future__ import annotations

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from django.views.decorators.http import require_GET


@require_GET
def healthcheck(_request):
    """Liveness probe for Fly.io / k8s."""
    return JsonResponse({"status": "ok", "service": "paybridge"})


api_v1_patterns = [
    path("auth/", include("apps.accounts.urls_auth")),
    path("api-keys/", include("apps.api_keys.urls")),
    path("payment_intents/", include("apps.payments.urls")),
    path("charges/", include("apps.payments.urls_charges")),
    path("refunds/", include("apps.payments.urls_refunds")),
    path("webhook_endpoints/", include("apps.webhooks.urls")),
]

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include((api_v1_patterns, "api_v1"))),
    path("dashboard/", include("apps.dashboard.urls")),
    path("health/", healthcheck, name="healthcheck"),
]

if settings.DEBUG and "debug_toolbar" in settings.INSTALLED_APPS:
    import debug_toolbar  # noqa: WPS433
    urlpatterns = [path("__debug__/", include(debug_toolbar.urls))] + urlpatterns

# Static files in dev (WhiteNoise handles in prod)
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
