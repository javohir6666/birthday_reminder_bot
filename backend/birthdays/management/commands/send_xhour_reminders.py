"""
X-Soat eslatmalari - tug'ilgan kunga 1 kun qolganida 23:45 da.
Cron: 45 23 * * * cd /path && python manage.py send_xhour_reminders
"""
import os
from datetime import date, timedelta
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[5] / ".env")  # project root
except ImportError:
    pass

from django.core.management.base import BaseCommand
from django.utils import timezone
from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode

from birthdays.models import BirthdayContact, BirthdayReminder

# Tarjimalar
XHOUR_TEXTS = {
    "uz": "⚠️ Diqqat! 15 daqiqadan so'ng '{name}'ning tug'ilgan kuni boshlanadi! 🥳 Tayyorgarlikni boshlaymizmi?",
    "ru": "⚠️ Внимание! Через 15 минут у {name} день рождения! 🥳 Начнём подготовку?",
    "en": "⚠️ Attention! In 15 minutes it's {name}'s birthday! 🥳 Ready to celebrate?",
}
BTN_TEXTS = {"uz": "🎥 Tabrik Story yaratish", "ru": "🎥 Создать видео-поздравление", "en": "🎥 Create greeting video"}


class Command(BaseCommand):
    help = "X-Soat eslatmalarini yuborish (cron: har kuni 23:45 da)"

    def handle(self, *args, **options):
        run()


def run():
    bot_token = os.getenv("BOT_TOKEN")  # .env dan (settings yoki dotenv)
    if not bot_token:
        print("BOT_TOKEN topilmadi. .env da o'rnating.")
        return

    bot = Bot(token=bot_token)
    tomorrow = date.today() + timedelta(days=1)

    # Ertangi kunda tug'ilgan kunlar
    contacts = BirthdayContact.objects.filter(
        birthday__month=tomorrow.month,
        birthday__day=tomorrow.day,
    ).select_related("owner")

    sent = 0
    for contact in contacts:
        owner = contact.owner
        lang = owner.language_code or "uz"
        if lang not in XHOUR_TEXTS:
            lang = "uz"

        text = XHOUR_TEXTS[lang].format(name=contact.name)

        try:
            markup = InlineKeyboardMarkup([
                [InlineKeyboardButton(BTN_TEXTS[lang], callback_data=f"create_greeting:{contact.id}")]
            ])
            bot.send_message(
                chat_id=owner.telegram_user_id,
                text=text,
                parse_mode=ParseMode.HTML,
                reply_markup=markup,
            )
            BirthdayReminder.objects.get_or_create(contact=contact, defaults={"notified_at": timezone.now()})
            sent += 1
            print(f"Yuborildi: {owner.telegram_user_id} - {contact.name}")
        except Exception as e:
            print(f"Xato {owner.telegram_user_id}: {e}")

    print(f"Jami: {sent} ta eslatma yuborildi.")


if __name__ == "__main__":
    run()
