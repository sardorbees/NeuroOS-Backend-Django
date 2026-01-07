from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class Ledger(models.Model):
    """
    Все изменения баланса через Ledger!
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='product_ledger_entries'  # <--- уникальное имя
    )
    balance_before = models.DecimalField(max_digits=12, decimal_places=2)
    balance_after = models.DecimalField(max_digits=12, decimal_places=2)
    type = models.CharField(max_length=50)  # task_hold, task_release, withdraw_hold...
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    meta = models.JSONField(default=dict)  # например, комментарии
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        indexes = [
            models.Index(fields=['user', 'type', 'created_at']),
        ]


class Withdraw(models.Model):
    """
    Withdraw workflow: approve -> pay -> reject
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('paid', 'Paid'),
        ('rejected', 'Rejected'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='withdraws')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    ledger_entry = models.ForeignKey(Ledger, null=True, blank=True, on_delete=models.SET_NULL)
    request_hash = models.CharField(max_length=128, unique=True)
    normalized_body = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['request_hash']),
        ]


class TaskHold(models.Model):
    """
    Частичная уникальность по user + task_id
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    task_id = models.IntegerField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'task_id'], name='unique_task_hold')
        ]