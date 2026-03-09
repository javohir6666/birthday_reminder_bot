"""Yordamchi funksiyalar."""
from .api_client import api
from .translations import t


async def get_user_lang(telegram_user_id: int) -> str:
    """API dan foydalanuvchi tilini olish."""
    try:
        profile = await api.get_profile(telegram_user_id)
        return profile.get("language_code", "uz") or "uz"
    except Exception:
        return "uz"
