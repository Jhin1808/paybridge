from django.contrib import admin

from apps.ledger.models import LedgerEntry


@admin.register(LedgerEntry)
class LedgerEntryAdmin(admin.ModelAdmin):
    list_display = ("created_at", "organization", "account", "direction", "amount_cents", "currency", "ref_type", "ref_id")
    list_filter = ("direction", "account", "currency")
    search_fields = ("ref_id", "organization__name")
    readonly_fields = ("id", "created_at")
    ordering = ("-created_at",)

    def has_add_permission(self, request) -> bool:  # pragma: no cover
        # Ledger entries must be created via services, never by hand
        return False
