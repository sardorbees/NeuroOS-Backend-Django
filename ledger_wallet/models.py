from django.db import models
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model

User = get_user_model()

class LedgerEntry(models.Model):
    TYPE_CHOICES = [
        ('task_hold', 'Task Hold'),
        ('task_release', 'Task Release'),
        ('withdraw_hold', 'Withdraw Hold'),
        ('withdraw_release', 'Withdraw Release'),
        ('withdraw_paid', 'Withdraw Paid'),
        ('admin_correction', 'Admin Correction'),
    ]

    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ledger_entries')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    note = models.TextField(blank=True, null=True)

    def clean(self):
        """
        Проверка правил sign-convention
        """
        if self.type == 'task_hold' and self.amount <= 0:
            raise ValidationError('task_hold должен быть положительным')
        elif self.type == 'task_release' and self.amount >= 0:
            raise ValidationError('task_release должен быть отрицательным')
        elif self.type == 'withdraw_hold' and self.amount >= 0:
            raise ValidationError('withdraw_hold должен быть отрицательным')
        elif self.type == 'withdraw_release' and self.amount <= 0:
            raise ValidationError('withdraw_release должен быть положительным')
        elif self.type == 'withdraw_paid' and self.amount != 0:
            raise ValidationError('withdraw_paid всегда = 0')
        elif self.type == 'admin_correction' and self.amount == 0:
            raise ValidationError('admin_correction должен быть ненулевым')

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user} | {self.type} | {self.amount} | {self.created_at}"

# Модель баланса пользователя
class Wallet(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='ledger_wallet' )
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def recalc_balance(self):
        """
        Пересчёт баланса (withdraw_paid игнорируется)
        """
        entries = self.user.ledger_entries.exclude(type='withdraw_paid')
        total = sum(entry.amount for entry in entries)
        self.balance = total
        self.save()

    def __str__(self):
        return f"{self.user} | Balance: {self.balance}"
