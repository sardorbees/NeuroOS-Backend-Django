from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models
from django.conf import settings
import uuid

class TaskState(models.TextChoices):
    AVAILABLE = "available", "Available"
    IN_PROGRESS = "in_progress", "In Progress"
    REVIEW = "review", "Review"
    DONE = "done", "Done"
    REJECTED = "rejected", "Rejected"
    CANCELLED = "cancelled", "Cancelled"



class User(AbstractUser):
    ROLE_CHOICES = [
        ('SYSTEM', 'System'),
        ('ADMIN', 'Admin'),
        ('EXECUTOR', 'Executor'),
    ]
    STATUS_CHOICES = [
        ('ready', 'Ready'),
        ('busy', 'Busy'),
        ('offline', 'Offline'),
    ]
    
    telegram_id = models.BigIntegerField(unique=True, null=True, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='EXECUTOR')
    balance_available = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    balance_pending = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='offline')
    skills = models.JSONField(default=dict, blank=True)

    # Исправляем конфликты с auth.User
    groups = models.ManyToManyField(
        Group,
        related_name='tasks_user_set',
        blank=True,
        help_text='The groups this user belongs to.',
        verbose_name='groups'
    )
    user_permissions = models.ManyToManyField(
        Permission,
        related_name='tasks_user_permissions_set',
        blank=True,
        help_text='Specific permissions for this user.',
        verbose_name='user permissions'
    )


class Task(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    state = models.CharField(
        max_length=20,
        choices=TaskState.choices,
        default=TaskState.AVAILABLE,
    )
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks_created')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks_assigned')
    deadline_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

class TaskHold(models.Model):
    task = models.OneToOneField(
        Task,
        on_delete=models.CASCADE,
        related_name="hold",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["task"],
                name="unique_tasks_task_hold",
            )
        ]

