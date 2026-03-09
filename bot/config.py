"""
Bot sozlamalari. .env yoki environment variables orqali yuklanadi.
"""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except ImportError:
    pass

# Loyiha ildizi
BASE_DIR = Path(__file__).resolve().parent.parent

# Telegram Bot Token (@BotFather dan olingan)
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

# Backend API base URL
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
BOT_API_SECRET = os.getenv("BOT_API_SECRET", "")
