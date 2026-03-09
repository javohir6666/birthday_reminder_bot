"""AI tabrik Story yaratish - qo'lda yoki X-Soat dan."""
from telegram import Update
from telegram.ext import (
    CallbackQueryHandler,
    ConversationHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from ..api_client import api
from ..keyboards import get_contacts_pagination_keyboard, get_main_menu, get_skip_inline
from ..translations import t
from ..utils import get_user_lang

PER_PAGE = 10

GREETING_SELECT = 0
GREETING_NOTE = 1


async def greeting_select_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Entry: Tabrik yaratish tugmasi - kontaktlarni sahifalangan ko'rsatish."""
    user = update.effective_user
    if not user:
        return ConversationHandler.END

    lang = await get_user_lang(user.id)
    try:
        contacts = await api.get_contacts(user.id)
    except Exception:
        await update.message.reply_text(t(lang, "list_error"))
        return ConversationHandler.END

    if not contacts:
        await update.message.reply_text(t(lang, "list_empty"))
        return ConversationHandler.END

    context.user_data["greeting_contacts"] = contacts
    context.user_data["greeting_lang"] = lang
    context.user_data["greeting_page"] = 0

    total_pages = max(1, (len(contacts) + PER_PAGE - 1) // PER_PAGE)
    text = t(lang, "greeting_select") + "\n\n" + t(lang, "greeting_page", page=1, total=total_pages)
    keyboard = get_contacts_pagination_keyboard(contacts, page=0, per_page=PER_PAGE, lang=lang)
    await update.message.reply_text(text, reply_markup=keyboard)
    return GREETING_SELECT


async def greeting_page_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Sahifa almashtirish (Prev/Next)."""
    query = update.callback_query
    await query.answer()

    if not query.data or not query.data.startswith("greeting_page:"):
        return GREETING_SELECT

    try:
        page = int(query.data.split(":")[1])
    except (IndexError, ValueError):
        return GREETING_SELECT

    contacts = context.user_data.get("greeting_contacts", [])
    lang = context.user_data.get("greeting_lang", "uz")
    if not contacts:
        await query.edit_message_text(t(lang, "list_empty"))
        return ConversationHandler.END

    context.user_data["greeting_page"] = page
    total_pages = max(1, (len(contacts) + PER_PAGE - 1) // PER_PAGE)
    text = t(lang, "greeting_select") + "\n\n" + t(lang, "greeting_page", page=page + 1, total=total_pages)
    keyboard = get_contacts_pagination_keyboard(contacts, page=page, per_page=PER_PAGE, lang=lang)
    await query.edit_message_text(text, reply_markup=keyboard)
    return GREETING_SELECT


async def select_contact_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Kontakt tanlandi -> note bosqichiga o'tish."""
    query = update.callback_query
    await query.answer()

    if not query.data or not query.data.startswith("select_contact:"):
        return GREETING_SELECT

    try:
        contact_id = int(query.data.split(":")[1])
    except (IndexError, ValueError):
        return GREETING_SELECT

    lang = context.user_data.get("greeting_lang", "uz")
    context.user_data["greeting_contact_id"] = contact_id
    context.user_data.pop("greeting_contacts", None)
    context.user_data.pop("greeting_page", None)

    await query.edit_message_text(
        t(lang, "greeting_note_prompt"),
        reply_markup=get_skip_inline(lang),
    )
    return GREETING_NOTE


async def create_greeting_entry(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Entry: create_greeting:123 callback."""
    query = update.callback_query
    await query.answer()

    if not query.data or not query.data.startswith("create_greeting"):
        return ConversationHandler.END

    parts = query.data.split(":")
    contact_id = int(parts[1]) if len(parts) > 1 else None
    if not contact_id:
        await query.edit_message_text(t("uz", "error"))
        return ConversationHandler.END

    user = update.effective_user
    if not user:
        return ConversationHandler.END

    lang = await get_user_lang(user.id)
    context.user_data["greeting_contact_id"] = contact_id
    context.user_data["greeting_lang"] = lang

    await query.edit_message_text(
        t(lang, "greeting_note_prompt"),
        reply_markup=get_skip_inline(lang),
    )
    return GREETING_NOTE


async def receive_greeting_note(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Matn yuborildi."""
    return await _finish_greeting(update, context, update.message.text.strip() if update.message else "")


async def skip_greeting_note(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Skip tugmasi."""
    query = update.callback_query
    await query.answer()
    return await _finish_greeting(update, context, "")


async def _finish_greeting(update: Update, context: ContextTypes.DEFAULT_TYPE, note: str) -> int:
    user = update.effective_user
    contact_id = context.user_data.pop("greeting_contact_id", None)
    lang = context.user_data.pop("greeting_lang", "uz")

    if not user or not contact_id:
        return ConversationHandler.END

    chat_id = update.effective_chat.id if update.effective_chat else None
    if not chat_id:
        return ConversationHandler.END

    if update.callback_query:
        await update.callback_query.edit_message_text(t(lang, "greeting_creating"))
    else:
        await context.bot.send_message(chat_id, t(lang, "greeting_creating"))

    try:
        result = await api.create_greeting(user.id, contact_id, personal_note=note)
    except Exception:
        await context.bot.send_message(chat_id, t(lang, "error"))
        return ConversationHandler.END

    text = result.get("text", "")
    video_url = result.get("video_url")

    await context.bot.send_message(chat_id, t(lang, "greeting_ready"))
    if video_url:
        base = api.base_url.rstrip("/")
        full_url = base + video_url
        await context.bot.send_video(chat_id, video=full_url, caption=text)
    else:
        await context.bot.send_message(chat_id, text or t(lang, "greeting_ready"))
    await context.bot.send_message(chat_id, "✅", reply_markup=get_main_menu(lang))

    return ConversationHandler.END


def _greeting_create_regex():
    from ..translations import t
    return f"^({t('uz', 'btn_create_greeting')}|{t('ru', 'btn_create_greeting')}|{t('en', 'btn_create_greeting')})$"


async def _greeting_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Bekor qilish."""
    lang = context.user_data.get("greeting_lang", "uz")
    for k in list(context.user_data.keys()):
        if k.startswith("greeting_"):
            del context.user_data[k]
    await update.message.reply_text(t(lang, "add_contact_cancel"), reply_markup=get_main_menu(lang))
    return ConversationHandler.END


greeting_conv_handler = ConversationHandler(
    entry_points=[
        MessageHandler(filters.Regex(_greeting_create_regex()), greeting_select_start),
        CallbackQueryHandler(create_greeting_entry, pattern="^create_greeting:"),
    ],
    states={
        GREETING_SELECT: [
            CallbackQueryHandler(greeting_page_callback, pattern="^greeting_page:"),
            CallbackQueryHandler(select_contact_callback, pattern="^select_contact:"),
        ],
        GREETING_NOTE: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, receive_greeting_note),
            CallbackQueryHandler(skip_greeting_note, pattern="^skip_note$"),
        ],
    },
    fallbacks=[
        MessageHandler(filters.Regex("^/cancel$"), _greeting_cancel),
    ],
)

# Eski API uchun (main.py)
create_greeting_callback_handler = greeting_conv_handler
skip_greeting_handler = None  # ConversationHandler ichida
receive_greeting_note_handler = None
