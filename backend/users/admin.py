from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import TelegramUser


@admin.register(TelegramUser)
class TelegramUserAdmin(BaseUserAdmin):
    list_display = ["telegram_user_id", "telegram_username", "first_name", "last_name", "balance", "is_active"]
    list_filter = ["is_active", "is_staff"]
    search_fields = ["telegram_user_id", "telegram_username", "first_name", "last_name"]
    ordering = ["-created_at"]

    fieldsets = (
        (None, {"fields": ("telegram_user_id", "telegram_username", "first_name", "last_name", "language_code")}),
        ("Sozlamalar", {"fields": ("notification_time", "balance", "referral_code")}),
        ("Ruxsatlar", {"fields": ("is_active", "is_staff", "is_superuser")}),
    )
    add_fieldsets = (
        (None, {"fields": ("telegram_user_id",)}),
    )
