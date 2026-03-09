"""
Backend API bilan aloqa.
"""
import httpx

from .config import API_BASE_URL, BOT_API_SECRET


class BirthdayAPI:
    def __init__(self):
        self.base_url = API_BASE_URL.rstrip("/")
        self.headers = {}
        if BOT_API_SECRET:
            self.headers["X-Bot-Secret"] = BOT_API_SECRET

    def _user_headers(self, telegram_user_id: int) -> dict:
        h = dict(self.headers)
        h["X-Telegram-User-Id"] = str(telegram_user_id)
        return h

    async def register_user(self, telegram_user_id: int, **kwargs) -> dict:
        async with httpx.AsyncClient() as client:
            r = await client.post(
                f"{self.base_url}/api/users/register/",
                json={
                    "telegram_user_id": telegram_user_id,
                    "username": kwargs.get("username"),
                    "first_name": kwargs.get("first_name"),
                    "last_name": kwargs.get("last_name"),
                    "language_code": kwargs.get("language_code", "uz"),
                },
                headers=self.headers,
            )
            r.raise_for_status()
            return r.json()

    async def get_profile(self, telegram_user_id: int) -> dict:
        async with httpx.AsyncClient() as client:
            r = await client.get(
                f"{self.base_url}/api/users/profile/",
                headers=self._user_headers(telegram_user_id),
            )
            r.raise_for_status()
            return r.json()

    async def update_profile(self, telegram_user_id: int, **kwargs) -> dict:
        async with httpx.AsyncClient() as client:
            r = await client.patch(
                f"{self.base_url}/api/users/profile/",
                json=kwargs,
                headers=self._user_headers(telegram_user_id),
            )
            r.raise_for_status()
            return r.json()

    async def get_contacts(self, telegram_user_id: int) -> list:
        async with httpx.AsyncClient() as client:
            r = await client.get(
                f"{self.base_url}/api/birthdays/",
                headers=self._user_headers(telegram_user_id),
            )
            r.raise_for_status()
            return r.json()

    async def create_contact(
        self,
        telegram_user_id: int,
        name: str,
        birthday: str,
        relationship: str,
        personal_note: str = "",
        phone_number: str = "",
        telegram_contact_id: int | None = None,
    ) -> dict:
        async with httpx.AsyncClient() as client:
            data = {
                "name": name,
                "birthday": birthday,
                "relationship": relationship,
                "personal_note": personal_note,
                "phone_number": phone_number,
            }
            if telegram_contact_id:
                data["telegram_user_id"] = telegram_contact_id
            r = await client.post(
                f"{self.base_url}/api/birthdays/",
                json=data,
                headers=self._user_headers(telegram_user_id),
            )
            r.raise_for_status()
            return r.json()

    async def get_relationship_choices(self) -> list:
        async with httpx.AsyncClient() as client:
            r = await client.get(
                f"{self.base_url}/api/birthdays/relationship-choices/",
            )
            r.raise_for_status()
            return r.json()

    async def create_greeting(self, telegram_user_id: int, contact_id: int, personal_note: str = "") -> dict:
        async with httpx.AsyncClient(timeout=60.0) as client:
            r = await client.post(
                f"{self.base_url}/api/birthdays/{contact_id}/create-greeting/",
                json={"personal_note": personal_note},
                headers=self._user_headers(telegram_user_id),
            )
            r.raise_for_status()
            return r.json()

    async def ai_gift(self, telegram_user_id: int, person: str, budget: str = "", interests: str = "") -> dict:
        async with httpx.AsyncClient(timeout=30.0) as client:
            r = await client.post(
                f"{self.base_url}/api/birthdays/ai-gift/",
                json={"person": person, "budget": budget, "interests": interests},
                headers=self._user_headers(telegram_user_id),
            )
            r.raise_for_status()
            return r.json()


api = BirthdayAPI()
