from django.contrib import admin
from .models import LedgerEntry, Wallet

@admin.register(LedgerEntry)
class LedgerEntryAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'type', 'amount', 'created_at', 'note')
    list_filter = ('type', 'created_at')
    search_fields = ('user__username', 'note')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)

@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ('user', 'balance')
    search_fields = ('user__username',)
