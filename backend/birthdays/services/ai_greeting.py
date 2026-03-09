"""
AI tabrik - matn, TTS, video yaratish.
OpenAI API key kerak. .env: OPENAI_API_KEY=sk-...
"""
import os
from pathlib import Path
from datetime import datetime

# OPENAI_API_KEY .env dan
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[4] / ".env")
except ImportError:
    pass


def generate_greeting_text(
    contact_name: str,
    relationship: str,
    personal_note: str = "",
    lang: str = "uz",
) -> str:
    """
    AI orqali tabrik matnini yaratish.
    relationship: official, friendly, family, roast
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return _fallback_text(contact_name, relationship, lang)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        style = {
            "official": "rasmiy, professional",
            "friendly": "do'stona, qiziqarli",
            "family": "mehrli, oilaviy",
            "roast": "hazil, roast, qattiq hazil",
        }.get(relationship, "do'stona")

        lang_instructions = {
            "uz": "O'zbek tilida yozing.",
            "ru": "Напишите на русском языке.",
            "en": "Write in English.",
        }

        prompt = f"""Tug'ilgan kun uchun qisqa tabrik matni yozing.
Shaxs: {contact_name}
Uslub: {style}
{f"Qo'shimcha (shaxsiy xotira): {personal_note}" if personal_note else ""}
{lang_instructions.get(lang, lang_instructions["uz"])}
1-2 qator, emoji bilan. Juda qisqa va zamonaviy."""

        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        return _fallback_text(contact_name, relationship, lang) + f" ({e})"


def _fallback_text(name: str, relationship: str, lang: str) -> str:
    """API bo'lmasa oddiy matn."""
    if lang == "uz":
        return f"🎂 {name}, tug'ilgan kuning bilan! Omad va baxt tilaymiz! 🥳"
    if lang == "ru":
        return f"🎂 {name}, с днём рождения! Удачи и счастья! 🥳"
    return f"🎂 Happy birthday, {name}! Wishing you joy! 🥳"


def text_to_speech(text: str, output_path: str, lang: str = "uz") -> str | None:
    """
    Matnni ovozga aylantirish (TTS). OpenAI TTS ishlatiladi.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        lang_voice = {"uz": "alloy", "ru": "alloy", "en": "alloy"}

        response = client.audio.speech.create(
            model="tts-1",
            voice=lang_voice.get(lang, "alloy"),
            input=text,
        )
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        response.stream_to_file(output_path)
        return output_path
    except Exception:
        return None


def create_video_story(
    text: str,
    audio_path: str | None,
    output_path: str,
) -> str | None:
    """
    Matn + ovoz bilan 9:16 video story yaratish.
    moviepy kerak: pip install moviepy
    """
    try:
        from moviepy.editor import (
            AudioFileClip,
            CompositeVideoClip,
            TextClip,
            ColorClip,
        )

        # 9:16 o'lcham
        w, h = 1080, 1920
        duration = 5.0

        if audio_path and Path(audio_path).exists():
            audio = AudioFileClip(audio_path)
            duration = audio.duration

        # Fon
        background = ColorClip(size=(w, h), color=(30, 30, 50))
        background = background.set_duration(duration)

        # Matn (soddalashtirilgan - TextClip ba'zi tizimlarda murakkab)
        try:
            txt = TextClip(
                text,
                fontsize=48,
                color="white",
                font="Arial",
                size=(w - 100, None),
            )
            txt = txt.set_duration(duration).set_position("center")
            video = CompositeVideoClip([background, txt])
        except Exception:
            video = background

        if audio_path and Path(audio_path).exists():
            video = video.set_audio(AudioFileClip(audio_path))

        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        video.write_videofile(output_path, fps=24, codec="libx264", audio_codec="aac")
        video.close()
        return output_path
    except ImportError:
        return None
    except Exception:
        return None
