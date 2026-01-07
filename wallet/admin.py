from django.contrib import admin
from .models import Wallet, Withdrawal, Ledger, WalletHistory


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ("user", "balance_available", "balance_pending")


@admin.register(Withdrawal)
class WithdrawalAdmin(admin.ModelAdmin):
    list_display = ("id", "wallet", "amount", "status", "created_at")
    list_filter = ("status",)


@admin.register(Ledger)
class LedgerAdmin(admin.ModelAdmin):
    list_display = ("wallet", "type", "amount", "created_at")

@admin.register(WalletHistory)
class WalletHistoryAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'type',
        'amount',
        'created_at',
        'reference_task_id',
        'reference_withdrawal_id',
    )
    list_filter = (
        'type',
        'created_at',
        'user',
    )
    search_fields = (
        'user__username',
        'user__full_name',
        'reference_task_id',
        'reference_withdrawal_id',
    )
    ordering = ('-created_at',)
    readonly_fields = ('id', 'created_at')  # Эти поля только для чтения
    list_per_page = 50  # Кол-во записей на страницу

    fieldsets = (
        (None, {
            'fields': ('user', 'type', 'amount', 'meta')
        }),
        ('References', {
            'fields': ('reference_task_id', 'reference_withdrawal_id')
        }),
        ('Timestamps', {
            'fields': ('created_at',)
        }),
    )