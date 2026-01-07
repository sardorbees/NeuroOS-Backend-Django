# api/admin.py
from django.contrib import admin
from .models import IdempotencyKey

@admin.register(IdempotencyKey)
class IdempotencyKeyAdmin(admin.ModelAdmin):
    list_display = ('key', 'user', 'request_method', 'request_path', 'created_at')
    readonly_fields = ('request_hash', 'response_status', 'response_body', 'created_at', 'updated_at')
    search_fields = ('key', 'user__username', 'request_path')
