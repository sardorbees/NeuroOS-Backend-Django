# api_errors/admin.py
from django.contrib import admin
from .models import ErrorCatalog


@admin.register(ErrorCatalog)
class ErrorCatalogAdmin(admin.ModelAdmin):
    list_display = ("code", "message")
    search_fields = ("code",)
