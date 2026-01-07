from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = [
        ('SYSTEM', 'System'),
        ('ADMIN', 'Admin'),
        ('EXECUTOR', 'Executor'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='EXECUTOR')

    # Исправляем конфликты с auth.User
    groups = models.ManyToManyField(
        Group,
        related_name='tasks_user_set',  # <- любое уникальное имя
        blank=True,
        help_text='The groups this user belongs to.',
        verbose_name='groups'
    )
    user_permissions = models.ManyToManyField(
        Permission,
        related_name='tasks_user_permissions_set',  # <- любое уникальное имя
        blank=True,
        help_text='Specific permissions for this user.',
        verbose_name='user permissions'
    )


class Task(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks_created')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks_assigned')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
