"""
Bot klaviaturalari - asosiy menyu va inline tugmalar (tilda qarab).
"""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup

from .translations import t


def get_main_menu(lang: str = "uz") -> ReplyKeyboardMarkup:
    """Asosiy menyu - foydalanuvchi tiliga qarab."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(t(lang, "btn_add_person"))],
            [KeyboardButton(t(lang, "btn_my_list")), KeyboardButton(t(lang, "btn_create_greeting"))],
            [KeyboardButton(t(lang, "btn_ai_gift"))],
            [KeyboardButton(t(lang, "btn_profile"))],
        ],
        resize_keyboard=True,
        is_persistent=True,
    )


# Eski import uchun (tez orada o'chiriladi)
def main_menu_for(lang: str):
    return get_main_menu(lang)


def get_relationship_inline(lang: str = "uz") -> InlineKeyboardMarkup:
    """Aloqa darajasi - tilga qarab."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(t(lang, "rel_official"), callback_data="rel_official")],
            [InlineKeyboardButton(t(lang, "rel_friendly"), callback_data="rel_friendly")],
            [InlineKeyboardButton(t(lang, "rel_family"), callback_data="rel_family")],
            [InlineKeyboardButton(t(lang, "rel_roast"), callback_data="rel_roast")],
        ]
    )


def get_language_inline() -> InlineKeyboardMarkup:
    """Til tanlash - registratsiya va profil uchun."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton("Oʻzbekcha", callback_data="lang_uz")],
            [InlineKeyboardButton("Русский", callback_data="lang_ru")],
            [InlineKeyboardButton("English", callback_data="lang_en")],
        ]
    )


def get_skip_inline(lang: str = "uz") -> InlineKeyboardMarkup:
    """O'tkazib yuborish - AI xotira uchun."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(t(lang, "greeting_skip"), callback_data="skip_note")],
        ]
    )


def get_create_greeting_inline(lang: str = "uz") -> InlineKeyboardMarkup:
    """Tabrik Story - X-Soat eslatmasida."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(t(lang, "xhour_create_story"), callback_data="create_greeting")],
        ]
    )


def get_profile_settings_inline(lang: str = "uz") -> InlineKeyboardMarkup:
    """Profil sozlamalari - til, vaqt, balans."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(t(lang, "profile_til"), callback_data="profile_lang")],
            [InlineKeyboardButton(t(lang, "profile_eslatma"), callback_data="profile_time")],
            [InlineKeyboardButton(t(lang, "profile_balans_toldirish"), callback_data="profile_balance")],
        ]
    )


def get_time_suggestions_inline(lang: str = "uz") -> InlineKeyboardMarkup:
    """Eslatma vaqti variantlari."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton("23:45", callback_data="time_23:45")],
            [InlineKeyboardButton("08:00", callback_data="time_08:00")],
            [InlineKeyboardButton("09:00", callback_data="time_09:00")],
        ]
    )


def get_contacts_pagination_keyboard(
    contacts: list,
    page: int = 0,
    per_page: int = 10,
    lang: str = "uz",
) -> InlineKeyboardMarkup:
    """Kontaktlar ro'yxati - sahifalangan (10 ta/sahifa)."""
    total = len(contacts)
    total_pages = max(1, (total + per_page - 1) // per_page)
    page = max(0, min(page, total_pages - 1))
    start = page * per_page
    end = start + per_page
    page_contacts = contacts[start:end]

    rows = []
    for c in page_contacts:
        name = c.get("name", "?")
        cid = c.get("id")
        if cid is not None:
            rows.append([InlineKeyboardButton(name, callback_data=f"select_contact:{cid}")])

    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(t(lang, "greeting_prev"), callback_data=f"greeting_page:{page - 1}"))
    if page < total_pages - 1:
        nav.append(InlineKeyboardButton(t(lang, "greeting_next"), callback_data=f"greeting_page:{page + 1}"))
    if nav:
        rows.append(nav)

    return InlineKeyboardMarkup(inline_keyboard=rows)


# Eski API uchun (add_contact va boshqalar)
MAIN_MENU = get_main_menu("uz")
RELATIONSHIP_INLINE = get_relationship_inline("uz")
SKIP_INLINE = get_skip_inline("uz")
CREATE_GREETING_INLINE = get_create_greeting_inline("uz")
