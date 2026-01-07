# api/serializers.py
from rest_framework import serializers
from .models import IdempotencyKey

class IdempotencyKeySerializer(serializers.ModelSerializer):
    class Meta:
        model = IdempotencyKey
        fields = "__all__"
