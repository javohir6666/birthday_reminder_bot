"""
Telegram orqali autentifikatsiya - token kerak emas.
Bot X-Telegram-User-Id header orqali foydalanuvchini aniqlaydi.
"""
from django.conf import settings
from rest_framework import authentication
from rest_framework import exceptions

from .models import TelegramUser


class TelegramUserAuthentication(authentication.BaseAuthentication):
    """
    Bot backend API uchun. X-Telegram-User-Id header dan foydalanuvchini topadi.
    X-Bot-Secret (agar sozlangan bo'lsa) tekshiriladi.
    """

    def authenticate(self, request):
        telegram_user_id = request.headers.get("X-Telegram-User-Id")
        if not telegram_user_id:
            return None

        try:
            tid = int(telegram_user_id)
        except (ValueError, TypeError):
            raise exceptions.AuthenticationFailed("Noto'g'ri Telegram User ID")

        bot_secret = getattr(settings, "BOT_API_SECRET", None)
        if bot_secret:
            provided = request.headers.get("X-Bot-Secret", "")
            if provided != bot_secret:
                raise exceptions.AuthenticationFailed("Bot secret noto'g'ri")

        try:
            user = TelegramUser.objects.get(telegram_user_id=tid)
        except TelegramUser.DoesNotExist:
            raise exceptions.AuthenticationFailed("Foydalanuvchi topilmadi. Avval /start bering.")

        return (user, None)
