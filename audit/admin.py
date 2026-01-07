# audit/admin.py
from django.contrib import admin
from .models import AuditLog
import json

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'action_type', 'user', 'created_at', 'short_meta')
    list_filter = ('action_type', 'created_at')
    readonly_fields = ('user', 'action_type', 'meta', 'created_at')

    def has_add_permission(self, request):
        return False
    def has_change_permission(self, request, obj=None):
        return False
    def has_delete_permission(self, request, obj=None):
        return False

    def short_meta(self, obj):
        return json.dumps(obj.meta, ensure_ascii=False)[:50] + "..."
    short_meta.short_description = "Meta"
