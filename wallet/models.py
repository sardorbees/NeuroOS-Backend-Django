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
        max_digits=12,
        decimal_places=2,
        default=0,
    )
    balance_pending = models.DecimalField(
        max_digits=12,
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
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_REQUESTED)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f"Withdrawal({self.id}, {self.status})"


class Ledger(models.Model):
    TYPE_WITHDRAW_HOLD = "withdraw_hold"
    TYPE_WITHDRAW_RELEASE = "withdraw_release"
    TYPE_WITHDRAW_PAID = "withdraw_paid"

    TYPE_CHOICES = [
        (TYPE_WITHDRAW_HOLD, "Withdraw Hold"),
        (TYPE_WITHDRAW_RELEASE, "Withdraw Release"),
        (TYPE_WITHDRAW_PAID, "Withdraw Paid"),
    ]

    wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE, related_name="ledger")
    withdrawal = models.ForeignKey(Withdrawal, on_delete=models.CASCADE, null=True, blank=True)
    type = models.CharField(max_length=30, choices=TYPE_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

class WalletHistory(models.Model):
    TRANSACTION_TYPES = [
        ('task_hold', 'Task Hold'),
        ('task_release', 'Task Release'),
        ('withdraw_hold', 'Withdraw Hold'),
        ('withdraw_release', 'Withdraw Release'),
        ('withdraw_paid', 'Withdraw Paid'),
        ('admin_correction', 'Admin Correction'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, related_name='wallet_history', on_delete=models.CASCADE)
    type = models.CharField(max_length=30, choices=TRANSACTION_TYPES)
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    reference_task_id = models.UUIDField(null=True, blank=True)
    reference_withdrawal_id = models.UUIDField(null=True, blank=True)
    meta = models.JSONField(default=dict)

    class Meta:
        ordering = ['-created_at']