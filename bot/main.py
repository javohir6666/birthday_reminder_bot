"""
Birthday Reminder Bot - asosiy kirish nuqtasi.
"""
import sys
from pathlib import Path

# python main.py dan bot/ ichida ishlatish uchun
if __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import logging
from telegram.ext import ApplicationBuilder

from bot.config import BOT_TOKEN
from bot.handlers import (
    add_contact_conv_handler,
    gift_conv_handler,
    greeting_conv_handler,
    language_callback_handler,
    profile_callback_handler,
    setup_menu_handlers,
    start_handler,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def main() -> None:
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN o'rnatilmagan. .env yoki environment variable tekshiring.")

    application = (
        ApplicationBuilder()
        .token(BOT_TOKEN)
        .build()
    )

    # Handlerlar
    application.add_handler(start_handler)
    application.add_handler(language_callback_handler)
    application.add_handler(profile_callback_handler)
    application.add_handler(greeting_conv_handler)
    application.add_handler(add_contact_conv_handler)
    application.add_handler(gift_conv_handler)
    setup_menu_handlers(application)

    application.run_polling(allowed_updates=["message", "callback_query"])


if __name__ == "__main__":
    main()
