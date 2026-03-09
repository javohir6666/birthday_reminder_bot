"""
/start buyrug'i - ro'yxatdan o'tish, til tanlash, asosiy menyu.
"""
from telegram import Update
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes

from ..api_client import api
from ..keyboards import get_language_inline, get_main_menu
from ..translations import t


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if not user:
        return

    try:
        result = await api.register_user(
            telegram_user_id=user.id,
            username=user.username,
            first_name=user.first_name or "",
            last_name=user.last_name or "",
        )
    except Exception:
        await update.message.reply_text(t("uz", "error"))
        return

    created = result.get("created", False)
    profile = result.get("user", {})
    lang = profile.get("language_code", "uz") or "uz"

    # Yangi foydalanuvchi va til tanlanmagan
    if created and lang == "pending":
        context.user_data["language_choice_from_registration"] = True
        await update.message.reply_text(
            t("uz", "start_choose_lang"),
            reply_markup=get_language_inline(),
        )
        return

    menu = get_main_menu(lang)
    if created:
        text = t(lang, "start_welcome")
    else:
        text = t(lang, "start_back")

    await update.message.reply_text(text, reply_markup=menu)


async def language_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Til tanlandi - registratsiya yoki profil ichida."""
    query = update.callback_query
    await query.answer()

    if not query.data or not query.data.startswith("lang_"):
        return

    lang = query.data.replace("lang_", "")
    if lang not in ("uz", "ru", "en"):
        return

    user = update.effective_user
    if not user:
        return

    try:
        await api.update_profile(user.id, language_code=lang)
    except Exception:
        await query.edit_message_text(t("uz", "error"))
        return

    await query.edit_message_text(t(lang, "profile_lang_changed"))

    # Registratsiyadan kelgan bo'lsa - asosiy menyu yuborish
    if context.user_data.pop("language_choice_from_registration", False):
        await context.bot.send_message(
            chat_id=query.message.chat_id,
            text=t(lang, "start_welcome"),
            reply_markup=get_main_menu(lang),
        )


start_handler = CommandHandler("start", start)
language_callback_handler = CallbackQueryHandler(language_callback, pattern="^lang_")
