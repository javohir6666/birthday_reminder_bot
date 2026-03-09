from rest_framework import serializers

from .models import TelegramUser


class TelegramUserSerializer(serializers.ModelSerializer):
    referral_link = serializers.ReadOnlyField()
    notification_time = serializers.TimeField(format="%H:%M")

    class Meta:
        model = TelegramUser
        fields = [
            "id",
            "telegram_user_id",
            "telegram_username",
            "first_name",
            "last_name",
            "language_code",
            "notification_time",
            "balance",
            "referral_code",
            "referral_link",
        ]
        read_only_fields = fields


class TelegramUserRegisterSerializer(serializers.Serializer):
    """Bot /start berilganda ro'yxatdan o'tkazish uchun."""

    telegram_user_id = serializers.IntegerField()
    username = serializers.CharField(required=False, allow_blank=True)
    first_name = serializers.CharField(required=False, allow_blank=True)
    last_name = serializers.CharField(required=False, allow_blank=True)
    language_code = serializers.CharField(required=False, allow_blank=True)
