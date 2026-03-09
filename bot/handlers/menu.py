"""
Asosiy menyu tugmalari - tilda qarab.
"""
from telegram import Update
from telegram.ext import ContextTypes, MessageHandler, filters

from ..api_client import api
from ..keyboards import get_main_menu, get_profile_settings_inline
from ..translations import t
from ..utils import get_user_lang


async def my_list(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """📅 Mening ro'yxatim."""
    user = update.effective_user
    if not user:
        return

    lang = await get_user_lang(user.id)

    try:
        contacts = await api.get_contacts(user.id)
    except Exception:
        await update.message.reply_text(t(lang, "list_error"))
        return

    if not contacts:
        await update.message.reply_text(t(lang, "list_empty"))
        return

    lines = []
    for c in contacts:
        bd = (c.get("birthday", "") or "")[:10]
        rel = c.get("relationship_display", "")
        lines.append(f"• {c.get('name', '?')} — {bd} ({rel})")

    text = t(lang, "list_title") + "\n\n" + "\n".join(lines)
    await update.message.reply_text(text, parse_mode="HTML")




async def profile_settings(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """⚙️ Profil va Sozlamalar."""
    user = update.effective_user
    if not user:
        return

    lang = await get_user_lang(user.id)

    try:
        profile = await api.get_profile(user.id)
    except Exception:
        await update.message.reply_text(t(lang, "profile_error"))
        return

    balance = profile.get("balance", 0)
    ref_link = profile.get("referral_link", "-")

    text = (
        t(lang, "profile_title") + "\n\n"
        + t(lang, "profile_balance", balance=balance) + "\n"
        + t(lang, "profile_referral", link=ref_link)
    )
    await update.message.reply_text(
        text,
        parse_mode="HTML",
        reply_markup=get_profile_settings_inline(lang),
    )


def setup_menu_handlers(application):
    """Menyu tugmalarini qo'shish. (AI Gift - gift_conv_handler da)."""
    application.add_handler(MessageHandler(
        filters.Regex("^(📅 Mening ro'yxatim|📅 Мой список|📅 My list)$"), my_list
    ))
    application.add_handler(MessageHandler(
        filters.Regex("^(⚙️ Profil va Sozlamalar|⚙️ Профиль и настройки|⚙️ Profile & Settings)$"),
        profile_settings,
    ))
