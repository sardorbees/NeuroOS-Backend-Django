from django.contrib import admin
from .models import Task, Ledger, User

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['id', 'title']
    search_fields = ['title']

@admin.register(Ledger)
class LedgerAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'reference_task', 'type', 'amount', 'created_at']
    list_filter = ['type', 'created_at']
    search_fields = ['user__username', 'reference_task__title']
    readonly_fields = ['created_at']

@admin.register(User)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ['id', 'username', 'email', 'balance_available', 'balance_frozen']
    search_fields = ['username', 'email']
    readonly_fields = ['id']
