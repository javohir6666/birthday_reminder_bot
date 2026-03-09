"""
Kontakt qo'shish - bosqichma-bosqich ConversationHandler.
"""
import re
from datetime import datetime

from telegram import Update
from telegram.ext import (
    CallbackQueryHandler,
    ConversationHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from ..api_client import api
from ..keyboards import get_main_menu, get_relationship_inline
from ..translations import t
from ..utils import get_user_lang

# Conversation states
NAME = 1
BIRTHDAY = 2
RELATIONSHIP = 3

# Relationship callback_data -> API value
REL_MAP = {
    "rel_official": "official",
    "rel_friendly": "friendly",
    "rel_family": "family",
    "rel_roast": "roast",
}


def parse_birthday(text: str) -> str | None:
    """
    Sanani parse qilish: 12.05, 12 may, 12-05-1990, 1990-05-12 va boshqalar.
    API ga YYYY-MM-DD formatida qaytaradi.
    """
    text = text.strip()
    year = datetime.now().year

    # 12.05, 12/05, 12-05
    m = re.match(r"^(\d{1,2})[./\-](\d{1,2})(?:[./\-](\d{4}))?$", text)
    if m:
        day, month, y = int(m.group(1)), int(m.group(2)), m.group(3)
        if y:
            year = int(y)
        try:
            d = datetime(year, month, day)
            return d.strftime("%Y-%m-%d")
        except ValueError:
            return None

    # 12 may, 12 may 1990
    months_uz = {
        "yanvar": 1, "fevral": 2, "mart": 3, "aprel": 4, "may": 5, "iyun": 6,
        "iyul": 7, "avgust": 8, "sentabr": 9, "oktabr": 10, "noyabr": 11, "dekabr": 12,
    }
    for name, num in months_uz.items():
        m = re.search(rf"(\d{{1,2}})\s+{name}(?:\s+(\d{{4}}))?", text, re.I)
        if m:
            day = int(m.group(1))
            year = int(m.group(2)) if m.group(2) else year
            try:
                d = datetime(year, num, day)
                return d.strftime("%Y-%m-%d")
            except ValueError:
                return None

    # YYYY-MM-DD
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", text)
    if m:
        try:
            d = datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            return d.strftime("%Y-%m-%d")
        except ValueError:
            return None

    return None


def get_name_from_contact(contact) -> str:
    """Telegram contact object dan ism olish."""
    if contact.first_name or contact.last_name:
        return " ".join(filter(None, [contact.first_name, contact.last_name])).strip()
    return contact.phone_number or "Nomalum"


async def add_contact_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Entry point: Odam qo'shish tugmasi."""
    user = update.effective_user
    lang = await get_user_lang(user.id) if user else "uz"
    context.user_data["add_contact_lang"] = lang
    await update.message.reply_text(t(lang, "add_contact_prompt"))
    return NAME


async def receive_name_or_contact(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Kontakt yoki matn (ism) qabul qilish."""
    user = update.effective_user
    if not user:
        return ConversationHandler.END

    name = None
    telegram_contact_id = None
    phone = ""

    lang = context.user_data.get("add_contact_lang", "uz")

    if update.message.contact:
        contact = update.message.contact
        name = get_name_from_contact(contact)
        telegram_contact_id = contact.user_id if contact.user_id else None
        phone = contact.phone_number or ""
    elif update.message.text:
        name = update.message.text.strip()
        if len(name) < 2:
            await update.message.reply_text(t(lang, "add_contact_name_short"))
            return NAME

    if not name:
        await update.message.reply_text(t(lang, "add_contact_need_input"))
        return NAME

    context.user_data["contact_name"] = name
    context.user_data["contact_telegram_id"] = telegram_contact_id
    context.user_data["contact_phone"] = phone

    await update.message.reply_text(t(lang, "add_contact_birthday_prompt", name=name))
    return BIRTHDAY


async def receive_birthday(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Tug'ilgan kun qabul qilish."""
    text = update.message.text
    birthday = parse_birthday(text)
    lang = context.user_data.get("add_contact_lang", "uz")

    if not birthday:
        await update.message.reply_text(t(lang, "add_contact_birthday_invalid"))
        return BIRTHDAY

    context.user_data["contact_birthday"] = birthday

    await update.message.reply_text(
        t(lang, "add_contact_choose_relation"),
        reply_markup=get_relationship_inline(lang),
    )
    return RELATIONSHIP


async def receive_relationship(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Inline tugma orqali aloqa darajasi."""
    query = update.callback_query
    await query.answer()

    rel_key = query.data
    if rel_key not in REL_MAP:
        return RELATIONSHIP

    user = update.effective_user
    if not user:
        return ConversationHandler.END

    name = context.user_data.get("contact_name")
    birthday = context.user_data.get("contact_birthday")
    personal_note = context.user_data.get("contact_personal_note", "")
    phone = context.user_data.get("contact_phone", "")
    telegram_contact_id = context.user_data.get("contact_telegram_id")

    lang = context.user_data.get("add_contact_lang", "uz")

    try:
        await api.create_contact(
            telegram_user_id=user.id,
            name=name,
            birthday=birthday,
            relationship=REL_MAP[rel_key],
            personal_note=personal_note,
            phone_number=phone,
            telegram_contact_id=telegram_contact_id,
        )
    except Exception:
        await query.edit_message_text(t(lang, "add_contact_error"))
        return ConversationHandler.END

    await query.edit_message_text(t(lang, "add_contact_saved"))
    await context.bot.send_message(
        chat_id=query.message.chat_id,
        text="✅",
        reply_markup=get_main_menu(lang),
    )

    for key in list(context.user_data.keys()):
        if key.startswith("contact_") or key == "add_contact_lang":
            del context.user_data[key]

    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Bekor qilish."""
    lang = context.user_data.get("add_contact_lang", "uz")
    await update.message.reply_text(t(lang, "add_contact_cancel"), reply_markup=get_main_menu(lang))
    for key in list(context.user_data.keys()):
        if key.startswith("contact_") or key == "add_contact_lang":
            del context.user_data[key]
    return ConversationHandler.END


def _add_person_regex():
    from ..translations import t
    uz = t("uz", "btn_add_person")
    ru = t("ru", "btn_add_person")
    en = t("en", "btn_add_person")
    return f"^({uz}|{ru}|{en})$"


add_contact_conv_handler = ConversationHandler(
    entry_points=[
        MessageHandler(filters.Regex(_add_person_regex()), add_contact_start),
    ],
    states={
        NAME: [
            MessageHandler(filters.CONTACT, receive_name_or_contact),
            MessageHandler(filters.TEXT & ~filters.COMMAND, receive_name_or_contact),
        ],
        BIRTHDAY: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, receive_birthday),
        ],
        RELATIONSHIP: [
            CallbackQueryHandler(receive_relationship, pattern="^rel_"),
        ],
    },
    fallbacks=[
        MessageHandler(filters.Regex("^/cancel$"), cancel),
    ],
)
