from django.contrib import admin
from .models import Wallet, Withdrawal, Ledger


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ("user", "balance_available", "balance_pending")


@admin.register(Withdrawal)
class WithdrawalAdmin(admin.ModelAdmin):
    list_display = ("id", "wallet", "amount", "status", "requested_at")
    list_filter = ("status",)


@admin.register(Ledger)
class LedgerAdmin(admin.ModelAdmin):
    list_display = ("user", "type", "amount", "reference_task_id", "reference_withdrawal_id", "created_at")
    list_filter = ("type", "created_at")
    search_fields = ("user__username", "reference_task_id", "reference_withdrawal_id")
    readonly_fields = ("id", "created_at")