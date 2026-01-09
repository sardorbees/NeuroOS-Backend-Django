# models.py
import uuid

from django.db import models
from django.utils import timezone


class User(models.Model):
    ROLE_CHOICES = [
        ('executor', 'Executor'),
        ('admin', 'Admin'),
        ('system', 'System'),
    ]

    STATUS_CHOICES = [
        ('ready', 'Ready'),
        ('busy', 'Busy'),
        ('offline', 'Offline'),
    ]

    telegram_id = models.BigIntegerField(primary_key=True)
    username = models.TextField(blank=True, null=True)
    full_name = models.TextField(blank=True, null=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, blank=True, default='executor')
    balance_available = models.DecimalField(max_digits=18, decimal_places=2, blank=True, default=0)
    balance_pending = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, blank=True, default='offline')
    skills = models.JSONField(blank=True, null=True)  # <-- исправлено
    created_at = models.DateTimeField(default=timezone.now)
    phone_number = models.TextField()

    def __str__(self):
        return f"{self.full_name or self.username} ({self.telegram_id})"

    @classmethod
    def get_by_phone_number(cls, phone_number: str):
        return cls.objects.filter(phone_number=phone_number).first()

    @classmethod
    def get_telegram_id_by_phone_number(cls, phone_number: str):
        user = cls.objects.filter(phone_number=phone_number).first()
        if not user:
            return None
        return user.telegram_id


class Task(models.Model):
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('in_progress', 'In Progress'),
        ('review', 'Review'),
        ('done', 'Done'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.TextField()
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=18, decimal_places=2)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='available')
    assignee = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='tasks')
    required_skills = models.JSONField(blank=True, null=True)  # <-- исправлено
    deadline_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.title


class Withdrawal(models.Model):
    STATUS_CHOICES = [
        ('requested', 'Requested'),
        ('approved', 'Approved'),
        ('paid', 'Paid'),
        ('rejected', 'Rejected'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='withdrawals')
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='requested')
    requested_at = models.DateTimeField(default=timezone.now)
    reviewed_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL,
                                    related_name='withdrawals_reviewed')
    reviewed_at = models.DateTimeField(null=True, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    rejected_at = models.DateTimeField(null=True, blank=True)
    meta = models.JSONField(blank=True, null=True)  # <-- исправлено

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user'],
                condition=models.Q(status__in=['requested', 'approved']),
                name='unique_active_withdrawal_per_user'
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.amount} ({self.status})"


class Ledger(models.Model):
    TYPE_CHOICES = [
        ('task_hold', 'Task Hold'),
        ('task_release', 'Task Release'),
        ('withdraw_hold', 'Withdraw Hold'),
        ('withdraw_release', 'Withdraw Release'),
        ('withdraw_paid', 'Withdraw Paid'),
        ('admin_correction', 'Admin Correction'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ledger_entries')
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    reference_task = models.ForeignKey(Task, null=True, blank=True, on_delete=models.SET_NULL,
                                       related_name='ledger_entries')
    reference_withdrawal = models.ForeignKey(Withdrawal, null=True, blank=True, on_delete=models.SET_NULL,
                                             related_name='ledger_entries')
    created_at = models.DateTimeField(default=timezone.now)
    meta = models.JSONField(blank=True, null=True)  # <-- исправлено

    def __str__(self):
        return f"{self.type} - {self.amount} for {self.user}"
