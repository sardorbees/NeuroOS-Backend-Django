# api_errors/models.py
from django.db import models


class ErrorCatalog(models.Model):
    code = models.CharField(max_length=64, unique=True)
    message = models.CharField(max_length=255)

    class Meta:
        verbose_name = "API Error"
        verbose_name_plural = "API Errors"

    def __str__(self):
        return self.code
