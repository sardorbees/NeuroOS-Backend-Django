# admin.py
from django.contrib import admin
from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "created_at",
        "updated_at",
    )

    list_filter = ("created_at",)
    search_fields = ("id",)
    ordering = ("-created_at",)

    readonly_fields = ("id", "created_at", "updated_at")

    fieldsets = (
        ("Timestamps (UTC)", {
            "fields": ("created_at", "updated_at"),
        }),
    )
