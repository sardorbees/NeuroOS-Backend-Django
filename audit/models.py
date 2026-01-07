# audit/models.py
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class AuditLog(models.Model):
    ACTION_CHOICES = [
        ('ledger', 'Ledger Operation'),
        ('task', 'Task Transition'),
        ('withdrawal', 'Withdrawal Transition'),
        ('admin', 'Admin Action'),
        ('auth', '401/403 Event'),
    ]

    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    action_type = models.CharField(max_length=50, choices=ACTION_CHOICES)
    meta = models.JSONField()  # Structured JSON log
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Audit Log"
        verbose_name_plural = "Audit Logs"

    def __str__(self):
        return f"{self.action_type} by {self.user} at {self.created_at}"
