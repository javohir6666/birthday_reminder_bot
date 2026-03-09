"""
TelegramUser model - foydalanuvchi faqat /start buyrug'i orqali ro'yxatdan o'tadi.
Tokenlar ishlatilmaydi, faqat Telegram ma'lumotlari saqlanadi.
"""
import secrets
from datetime import time

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class TelegramUserManager(BaseUserManager):
    """Telegram orqali ro'yxatdan o'tgan foydalanuvchilar uchun manager."""

    def create_user(self, telegram_user_id, password=None, **extra_fields):
        if not telegram_user_id:
            raise ValueError("telegram_user_id majburiy")
        user = self.model(telegram_user_id=telegram_user_id, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, telegram_user_id, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(telegram_user_id, password=password, **extra_fields)

    def get_or_create_from_telegram(self, telegram_user_id, **kwargs):
        """Birinchi /start berilganda foydalanuvchini ro'yxatga oladi yoki qaytaradi."""
        user, created = self.get_or_create(
            telegram_user_id=telegram_user_id,
            defaults={
                "telegram_username": kwargs.get("username") or "",
                "first_name": kwargs.get("first_name") or "",
                "last_name": kwargs.get("last_name") or "",
                "language_code": kwargs.get("language_code") or "pending",
            },
        )
        if not created and any(kwargs.get(k) for k in ("username", "first_name", "last_name")):
            updated = False
            if kwargs.get("username") and user.telegram_username != kwargs["username"]:
                user.telegram_username = kwargs["username"]
                updated = True
            if kwargs.get("first_name") is not None and user.first_name != kwargs["first_name"]:
                user.first_name = kwargs.get("first_name", "")
                updated = True
            if kwargs.get("last_name") is not None and user.last_name != kwargs["last_name"]:
                user.last_name = kwargs.get("last_name", "")
                updated = True
            if updated:
                user.save(update_fields=["telegram_username", "first_name", "last_name", "updated_at"])
        return user, created


class TelegramUser(AbstractBaseUser, PermissionsMixin):
    """
    Telegram foydalanuvchisi. /start birinchi marta berilganda avtomatik ro'yxatdan o'tadi.
    Token autentifikatsiya ishlatilmaydi.
    """

    telegram_user_id = models.BigIntegerField(
        "Telegram ID",
        unique=True,
        db_index=True,
        help_text="Telegramdan olingan user id",
    )
    telegram_username = models.CharField(
        "Telegram username",
        max_length=255,
        blank=True,
        help_text="@username (ixtiyoriy)",
    )
    first_name = models.CharField("Ism", max_length=255, blank=True)
    last_name = models.CharField("Familiya", max_length=255, blank=True)
    language_code = models.CharField(
        "Til kodi",
        max_length=10,
        blank=True,
        default="uz",
    )

    # Sozlamalar
    notification_time = models.TimeField(
        "Eslatma vaqti",
        default=time(23, 45),
        help_text="Tug'ilgan kun oldingi kuni eslatma vaqti",
    )

    # Balans va referal
    balance = models.PositiveIntegerField(
        "Balans (so'm)",
        default=0,
    )
    referral_code = models.CharField(
        "Referal kodi",
        max_length=32,
        unique=True,
        blank=True,
        db_index=True,
    )

    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "telegram_user_id"
    REQUIRED_FIELDS = []

    objects = TelegramUserManager()

    def save(self, *args, **kwargs):
        if not self.referral_code:
            self.referral_code = secrets.token_urlsafe(8)
        super().save(*args, **kwargs)

    @property
    def referral_link(self):
        """Referal havolasi (bot username keyin qo'shiladi)."""
        return f"https://t.me/YourBot?start=ref_{self.referral_code}"

    class Meta:
        verbose_name = "Telegram foydalanuvchi"
        verbose_name_plural = "Telegram foydalanuvchilar"

    def __str__(self):
        name = self.get_full_name() or self.telegram_username or str(self.telegram_user_id)
        return f"{name} ({self.telegram_user_id})"

    def get_full_name(self):
        parts = [self.first_name, self.last_name]
        return " ".join(p for p in parts if p).strip() or ""
