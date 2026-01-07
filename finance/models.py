from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Balance(models.Model):
    """
    КЭШ баланса (source-of-truth выдачи баланса)
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="balance")
    amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user} | {self.amount}"


class Ledger(models.Model):
    """
    SOURCE-OF-TRUTH факта изменения денег
    """
    class Operation(models.TextChoices):
        DEPOSIT = "deposit", "Deposit"
        WITHDRAW = "withdraw", "Withdraw"
        ADJUST = "adjust", "Adjust"
        TRANSFER_IN = "transfer_in", "Transfer In"
        TRANSFER_OUT = "transfer_out", "Transfer Out"

    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name="finance_ledger")

    amount = models.DecimalField(max_digits=14, decimal_places=2)
    operation = models.CharField(max_length=32, choices=Operation.choices)

    balance_before = models.DecimalField(max_digits=14, decimal_places=2)
    balance_after = models.DecimalField(max_digits=14, decimal_places=2)

    reference = models.CharField(max_length=128, blank=True, null=True)
    meta = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]
        indexes = [
            models.Index(fields=["user", "created_at"]),
        ]

    def __str__(self):
        return f"{self.user} | {self.operation} | {self.amount}"
