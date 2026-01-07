from django.db import models, transaction, IntegrityError
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    balance_available = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    balance_frozen = models.DecimalField(max_digits=12, decimal_places=2, default=0)

class Task(models.Model):
    title = models.CharField(max_length=255)

class Ledger(models.Model):
    TASK_HOLD = 'task_hold'
    TASK_RELEASE = 'task_release'
    TYPE_CHOICES = [
        (TASK_HOLD, 'Task Hold'),
        (TASK_RELEASE, 'Task Release'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ledger_entries')
    reference_task = models.ForeignKey(Task, on_delete=models.CASCADE, null=True, blank=True)
    type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['reference_task'],
                condition=models.Q(type='task_hold'),  # <--- используем строку напрямую
                name='unique_task_hold_per_task'
            )
        ]