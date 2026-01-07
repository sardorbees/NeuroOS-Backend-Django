# audit/serializers.py
from rest_framework import serializers
from .models import AuditLog

class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = ['id', 'user', 'action_type', 'meta', 'created_at']
        read_only_fields = ['id', 'user', 'action_type', 'meta', 'created_at']
