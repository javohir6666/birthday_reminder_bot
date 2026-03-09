# 🎂 Birthday Reminder Bot

Telegram bot - tug'ilgan kunlarni eslab qolish va AI yordamida tabrik yaratish.

## Loyiha tuzilishi

```
birthday_reminder_bot/
├── backend/          # Django REST API
│   ├── config/       # Django sozlamalari
│   ├── users/        # TelegramUser model va API
│   └── birthdays/    # Kontaktlar va tug'ilgan kunlar API
├── bot/              # Telegram bot
│   ├── handlers/     # Start, menyu, kontakt qo'shish
│   └── main.py       # Ishga tushirish
└── venv/
```

## Backend (DRF) ishga tushirish

```bash
cd backend
python manage.py runserver
```

### API endpoints

| Metod | URL | Tavsif |
|-------|-----|--------|
| POST | `/api/users/register/` | /start berilganda ro'yxatdan o'tkazish |
| GET | `/api/users/profile/` | Profil va sozlamalar |
| GET/POST | `/api/birthdays/` | Kontaktlar ro'yxati / qo'shish |
| GET/PUT/DELETE | `/api/birthdays/<id>/` | Kontakt tahrirlash |
| GET | `/api/birthdays/relationship-choices/` | Aloqa darajalari |

### Autentifikatsiya

- **Register**: `AllowAny`, `X-Bot-Secret` (agar sozlangan bo'lsa)
- **Boshqa API**: `X-Telegram-User-Id` header (foydalanuvchi ID)

### Sozlash

`config/settings.py` da:
- `BOT_API_SECRET` - bot backend uchun maxfiy kalit (production uchun)

## Bot ishga tushirish

1. `.env` yarating (`.env.example` dan nusxa oling)
2. `BOT_TOKEN` ni @BotFather dan olingan token bilan to'ldiring
3. Backend server ishlatayotgan bo'lishi kerak

```bash
# Terminal 1 - Backend
cd backend
python manage.py runserver

# Terminal 2 - Bot
cd bot
python -m bot.main
```

### Bot funksiyalari

- **/start** - Ro'yxatdan o'tish, til tanlash (uz/ru/en), asosiy menyu
- **➕ Odam qo'shish** - Kontakt + tug'ilgan kun + aloqa darajasi
- **📅 Mening ro'yxatim** - Barcha kontaktlar
- **🎁 AI Sovg'a maslahatchisi** - Kriteriyalar bo'yicha sovg'a takliflari
- **⚙️ Profil va Sozlamalar** - Til, eslatma vaqti, balans, referal
- **X-Soat** - Tug'ilgan kundan 1 kun oldin 23:45 da eslatma
- **AI Tabrik Story** - Matn, TTS, video yaratish

### X-Soat cron

```bash
# Har kuni 23:45 da (Tashkent vaqti)
45 23 * * * cd /path/to/backend && python manage.py send_xhour_reminders
```

### AI uchun .env

```
OPENAI_API_KEY=sk-...
```
