"""Profil sozlamalari - til, vaqt o'zgartirish."""
from telegram import Update
from telegram.ext import CallbackQueryHandler, ContextTypes, MessageHandler, filters

from ..api_client import api
from ..keyboards import get_language_inline, get_main_menu, get_profile_settings_inline, get_time_suggestions_inline
from ..translations import t
from ..utils import get_user_lang

# Vaqt tanlash conversation state
TIME_SELECT = 1


async def profile_lang_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Profil > Til - inline til tanlash."""
    query = update.callback_query
    await query.answer()

    if query.data != "profile_lang":
        return

    user = update.effective_user
    if not user:
        return

    lang = await get_user_lang(user.id)
    await query.edit_message_text(t(lang, "start_choose_lang"), reply_markup=get_language_inline())


async def profile_time_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Profil > Eslatma vaqti - variantlari."""
    query = update.callback_query
    await query.answer()

    if query.data != "profile_time":
        return

    user = update.effective_user
    if not user:
        return

    lang = await get_user_lang(user.id)
    await query.edit_message_text(
        t(lang, "profile_time_prompt"),
        reply_markup=get_time_suggestions_inline(lang),
    )


async def profile_time_select(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Vaqt tanlandi (time_23:45 yoki matn)."""
    query = update.callback_query
    await query.answer()

    user = update.effective_user
    if not user:
        return

    lang = await get_user_lang(user.id)

    if query.data.startswith("time_"):
        time_str = query.data.replace("time_", "")
    else:
        return

    try:
        await api.update_profile(user.id, notification_time=time_str)
    except Exception:
        await query.edit_message_text(t(lang, "error"))
        return

    await query.edit_message_text(t(lang, "profile_time_changed"))


async def profile_balance_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Profil > Balans to'ldirish - placeholder."""
    query = update.callback_query
    await query.answer()

    if query.data != "profile_balance":
        return

    user = update.effective_user
    if not user:
        return

    lang = await get_user_lang(user.id)

    if lang == "uz":
        msg = "💰 Balans to'ldirish tez orada qo'shiladi (Click, Payme)."
    elif lang == "ru":
        msg = "💰 Пополнение баланса скоро будет доступно (Click, Payme)."
    else:
        msg = "💰 Balance top-up coming soon (Click, Payme)."

    await query.edit_message_text(msg)


def get_profile_callback_handler():
    """Barcha profil callback larni birlashtiruvchi handler."""
    async def handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        query = update.callback_query
        if not query or not query.data:
            return

        data = query.data
        if data == "profile_lang":
            await profile_lang_callback(update, context)
        elif data == "profile_time":
            await profile_time_callback(update, context)
        elif data.startswith("time_"):
            await profile_time_select(update, context)
        elif data == "profile_balance":
            await profile_balance_callback(update, context)
        # lang_* - start.py dagi language_callback handle qiladi

    return CallbackQueryHandler(handler, pattern="^(profile_|time_)")


profile_callback_handler = get_profile_callback_handler()
