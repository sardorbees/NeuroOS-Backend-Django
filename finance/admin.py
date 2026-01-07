from django.contrib import admin
from .models import Balance, Ledger


@admin.register(Balance)
class BalanceAdmin(admin.ModelAdmin):
    list_display = ("user", "amount", "updated_at")
    readonly_fields = ("updated_at",)
    search_fields = ("user__username", "user__email")


@admin.register(Ledger)
class LedgerAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "operation",
        "amount",
        "balance_before",
        "balance_after",
        "created_at",
    )
    list_filter = ("operation",)
    search_fields = ("user__username", "reference")
    readonly_fields = (
        "user",
        "amount",
        "operation",
        "balance_before",
        "balance_after",
        "created_at",
        "meta",
        "reference",
    )
