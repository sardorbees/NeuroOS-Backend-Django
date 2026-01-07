# api/models.py
import uuid
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db.models import JSONField

User = get_user_model()

class IdempotencyKey(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    key = models.CharField(max_length=255, unique=True)
    request_hash = models.CharField(max_length=64)  # SHA256
    request_method = models.CharField(max_length=10, null=True, blank=True)
    request_path = models.CharField(max_length=255, null=True, blank=True)
    request_body = JSONField(null=True, blank=True)
    response_status = models.IntegerField(null=True, blank=True)
    response_body = JSONField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.key} by {self.user}"
