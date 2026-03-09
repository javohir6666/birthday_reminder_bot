"""
AI sovg'a maslahatchisi - kriteriyalarga qarab sovg'a takliflari.
"""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[4] / ".env")
except ImportError:
    pass


def suggest_gifts(
    person_description: str,
    budget: str = "",
    interests: str = "",
    lang: str = "uz",
) -> str:
    """
    AI orqali sovg'a takliflari.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return _fallback_suggestions(lang)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        lang_instruction = {
            "uz": "Javobni o'zbek tilida bering.",
            "ru": "Ответьте на русском языке.",
            "en": "Reply in English.",
        }

        prompt = f"""Sovg'a takliflari bering.
Kim uchun: {person_description}
{f"Byudjet: {budget} so'm" if budget else ""}
{f"Qiziqishlari: {interests}" if interests else ""}
3-5 ta konkret sovg'a taklif qiling. Har biri uchun qisqacha izoh.
{lang_instruction.get(lang, lang_instruction["uz"])}"""

        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        return _fallback_suggestions(lang) + f"\n\n(API xato: {e})"


def _fallback_suggestions(lang: str) -> str:
    if lang == "uz":
        return "1. 📚 Kitob\n2. 🎧 Quloqchinlar\n3. 🍫 Shawkolad to'plami\n4. 🌹 Gul\n5. 🎁 Surpriz quti"
    if lang == "ru":
        return "1. 📚 Книга\n2. 🎧 Наушники\n3. 🍫 Набор шоколада\n4. 🌹 Цветы\n5. 🎁 Подарочная корзина"
    return "1. 📚 Book\n2. 🎧 Headphones\n3. 🍫 Chocolate box\n4. 🌹 Flowers\n5. 🎁 Gift basket"
