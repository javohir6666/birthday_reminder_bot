from django.conf import settings
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import TelegramUser
from .serializers import TelegramUserRegisterSerializer, TelegramUserSerializer


class RegisterView(APIView):
    """Birinchi /start berilganda foydalanuvchini ro'yxatga oladi. Bot tomonidan chaqiriladi."""

    permission_classes = [AllowAny]

    def _check_bot_secret(self, request):
        secret = getattr(settings, "BOT_API_SECRET", None)
        if secret and request.headers.get("X-Bot-Secret") != secret:
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("Bot secret talab qilinadi")

    def post(self, request):
        self._check_bot_secret(request)
        serializer = TelegramUserRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user, created = TelegramUser.objects.get_or_create_from_telegram(
            telegram_user_id=data["telegram_user_id"],
            username=data.get("username"),
            first_name=data.get("first_name"),
            last_name=data.get("last_name"),
        )
        if data.get("language_code"):
            user.language_code = data["language_code"]
            user.save(update_fields=["language_code", "updated_at"])

        return Response(
            {
                "created": created,
                "user": TelegramUserSerializer(user).data,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class ProfileView(APIView):
    """Foydalanuvchi profil va sozlamalar."""

    def get(self, request):
        serializer = TelegramUserSerializer(request.user)
        return Response(serializer.data)

    def patch(self, request):
        """Til, eslatma vaqti va boshqa sozlamalarni yangilash."""
        user = request.user
        data = request.data

        if "language_code" in data:
            lang = data["language_code"]
            if lang in ("uz", "ru", "en"):
                user.language_code = lang
        if "notification_time" in data:
            t = data["notification_time"]  # "23:45" format
            try:
                from datetime import datetime
                dt = datetime.strptime(t, "%H:%M")
                user.notification_time = dt.time()
            except (ValueError, TypeError):
                pass

        user.save(update_fields=["language_code", "notification_time", "updated_at"])
        serializer = TelegramUserSerializer(user)
        return Response(serializer.data)
