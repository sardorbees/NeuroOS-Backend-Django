# admin.py
from django.contrib import admin
from .models import User, Task, Withdrawal, Ledger

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('telegram_id', 'username', 'full_name', 'role', 'status', 'balance_available', 'balance_pending', 'created_at')
    list_filter = ('role', 'status')
    search_fields = ('telegram_id', 'username', 'full_name')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'status', 'assignee', 'price', 'deadline_at', 'created_at')
    list_filter = ('status',)
    search_fields = ('title', 'description')
    readonly_fields = ('id', 'created_at')
    ordering = ('-created_at',)


@admin.register(Withdrawal)
class WithdrawalAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'amount', 'status', 'requested_at', 'reviewed_by', 'reviewed_at', 'paid_at', 'rejected_at')
    list_filter = ('status',)
    search_fields = ('user__username', 'user__full_name', 'id')
    readonly_fields = ('id', 'requested_at', 'reviewed_at', 'paid_at', 'rejected_at')
    ordering = ('-requested_at',)


@admin.register(Ledger)
class LedgerAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'amount', 'type', 'reference_task', 'reference_withdrawal', 'created_at')
    list_filter = ('type',)
    search_fields = ('user__username', 'user__full_name', 'id')
    readonly_fields = ('id', 'created_at')
    ordering = ('-created_at',)
