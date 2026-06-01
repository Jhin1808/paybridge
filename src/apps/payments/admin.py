from django.contrib import admin

from apps.payments.models import Charge, PaymentIntent, Refund


@admin.register(PaymentIntent)
class PaymentIntentAdmin(admin.ModelAdmin):
    list_display = ("id", "organization", "amount_cents", "currency", "status", "created_at")
    list_filter = ("status", "currency")
    search_fields = ("id", "description", "customer_email")
    readonly_fields = ("id", "created_at", "updated_at", "confirmed_at")


@admin.register(Charge)
class ChargeAdmin(admin.ModelAdmin):
    list_display = ("id", "organization", "payment_intent", "amount_cents", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("id", "payment_intent__id")


@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    list_display = ("id", "charge", "amount_cents", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("id", "charge__id", "reason")
