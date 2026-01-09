from django.contrib import admin
from .models import IdempotencyKey

@admin.register(IdempotencyKey)
class IdempotencyKeyAdmin(admin.ModelAdmin):
    list_display = ('key', 'user', 'endpoint', 'status_code', 'created_at', 'expires_at')
    readonly_fields = ('request_hash', 'status_code', 'response_data', 'created_at', 'expires_at')
    search_fields = ('key', 'user__username', 'endpoint')
