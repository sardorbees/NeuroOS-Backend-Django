from django.db import models
from django.contrib.auth import get_user_model
from django.conf import settings
import uuid

User = get_user_model()


class Wallet(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="wallet",
    )
    balance_available = models.DecimalField(
        max_digits=18,
        decimal_places=2,
        default=0,
    )
    balance_pending = models.DecimalField(
        max_digits=18,
        decimal_places=2,
        default=0,
    )

    def __str__(self):
        return (
            f"{self.user} | "
            f"available={self.balance_available} | "
            f"pending={self.balance_pending}"
        )


class Withdrawal(models.Model):
    STATUS_REQUESTED = "requested"
    STATUS_APPROVED = "approved"
    STATUS_REJECTED = "rejected"
    STATUS_PAID = "paid"

    STATUS_CHOICES = [
        (STATUS_REQUESTED, "Requested"),
        (STATUS_APPROVED, "Approved"),
        (STATUS_REJECTED, "Rejected"),
        (STATUS_PAID, "Paid"),
    ]

    wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE, related_name="withdrawals")
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_REQUESTED)
    requested_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    rejected_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    meta = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"Withdrawal({self.id}, {self.status})"


class Ledger(models.Model):
    TYPE_TASK_HOLD = "task_hold"
    TYPE_TASK_RELEASE = "task_release"
    TYPE_WITHDRAW_HOLD = "withdraw_hold"
    TYPE_WITHDRAW_RELEASE = "withdraw_release"
    TYPE_WITHDRAW_PAID = "withdraw_paid"
    TYPE_ADMIN_CORRECTION = "admin_correction"

    TYPE_CHOICES = [
        (TYPE_TASK_HOLD, "Task Hold"),
        (TYPE_TASK_RELEASE, "Task Release"),
        (TYPE_WITHDRAW_HOLD, "Withdraw Hold"),
        (TYPE_WITHDRAW_RELEASE, "Withdraw Release"),
        (TYPE_WITHDRAW_PAID, "Withdraw Paid (Audit)"),
        (TYPE_ADMIN_CORRECTION, "Admin Correction"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="wallet_ledger_entries")
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    type = models.CharField(max_length=30, choices=TYPE_CHOICES)
    reference_task_id = models.UUIDField(null=True, blank=True)
    reference_withdrawal_id = models.UUIDField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    meta = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            # Section 11.2: partial unique index for task_hold
            models.UniqueConstraint(
                fields=['reference_task_id'],
                condition=models.Q(type='task_hold'),
                name='unique_task_hold_sot'
            )
        ]

    def __str__(self):
        return f"{self.type} | {self.amount} | {self.user}"