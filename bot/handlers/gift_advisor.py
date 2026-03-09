"""AI sovg'a maslahatchisi - ConversationHandler."""
from telegram import Update
from telegram.ext import (
    CallbackQueryHandler,
    ConversationHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from ..api_client import api
from ..keyboards import get_main_menu
from ..translations import t
from ..utils import get_user_lang

GIFT_PERSON, GIFT_BUDGET, GIFT_INTERESTS = 1, 2, 3


async def gift_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user = update.effective_user
    lang = await get_user_lang(user.id) if user else "uz"
    context.user_data["gift_lang"] = lang
    await update.message.reply_text(t(lang, "gift_prompt"))
    return GIFT_PERSON


async def gift_person(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["gift_person"] = update.message.text.strip()
    lang = context.user_data.get("gift_lang", "uz")
    await update.message.reply_text(t(lang, "gift_budget"))
    return GIFT_BUDGET


async def gift_budget(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["gift_budget"] = update.message.text.strip()
    lang = context.user_data.get("gift_lang", "uz")
    await update.message.reply_text(t(lang, "gift_interests"))
    return GIFT_INTERESTS


async def gift_interests(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["gift_interests"] = update.message.text.strip()
    user = update.effective_user
    if not user:
        return ConversationHandler.END

    lang = context.user_data.get("gift_lang", "uz")
    person = context.user_data.get("gift_person", "")
    budget = context.user_data.get("gift_budget", "")
    interests = context.user_data.get("gift_interests", "")

    await update.message.reply_text("⏳...")

    try:
        result = await api.ai_gift(user.id, person=person, budget=budget, interests=interests)
        suggestions = result.get("suggestions", t(lang, "gift_placeholder"))
    except Exception:
        suggestions = t(lang, "error")

    await update.message.reply_text(
        t(lang, "gift_result", result=suggestions),
        parse_mode="HTML",
        reply_markup=get_main_menu(lang),
    )

    for k in ("gift_person", "gift_budget", "gift_interests", "gift_lang"):
        context.user_data.pop(k, None)

    return ConversationHandler.END


async def gift_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    lang = context.user_data.get("gift_lang", "uz")
    for k in list(context.user_data.keys()):
        if k.startswith("gift_"):
            del context.user_data[k]
    await update.message.reply_text(t(lang, "add_contact_cancel"), reply_markup=get_main_menu(lang))
    return ConversationHandler.END


gift_conv_handler = ConversationHandler(
    entry_points=[
        MessageHandler(
            filters.Regex("^(🎁 AI Sovg'a maslahatchisi|🎁 AI Консультант подарков|🎁 AI Gift advisor)$"),
            gift_start,
        ),
    ],
    states={
        GIFT_PERSON: [MessageHandler(filters.TEXT & ~filters.COMMAND, gift_person)],
        GIFT_BUDGET: [MessageHandler(filters.TEXT & ~filters.COMMAND, gift_budget)],
        GIFT_INTERESTS: [MessageHandler(filters.TEXT & ~filters.COMMAND, gift_interests)],
    },
    fallbacks=[MessageHandler(filters.Regex("^/cancel$"), gift_cancel)],
)
