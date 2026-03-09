"""
Birthday va Contact modellari.
"""
from django.conf import settings
from django.db import models


class RelationshipType(models.TextChoices):
    """Aloqa darajasi (botdagi inline tugmalar)."""

    OFFICIAL = "official", "👨‍💼 Rasmiy (Kasbdosh, Rahbar)"
    FRIENDLY = "friendly", "🤝 Do'stona (Yaqin o'rtoq)"
    FAMILY = "family", "❤️ Oilaviy (Ota-ona, aka-uka)"
    ROAST = "roast", "🔥 Roast / Qattiq hazil (Jigarlar uchun)"


class BirthdayContact(models.Model):
    """Tug'ilgan kuni saqlanadigan odam (kontakt)."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="birthday_contacts",
    )
    name = models.CharField("Ism", max_length=255)
    birthday = models.DateField("Tug'ilgan kun")

    # Telegram kontaktdan forward qilinganda
    telegram_user_id = models.BigIntegerField(
        "Telegram user ID",
        null=True,
        blank=True,
        help_text="Agar kontakt Telegram orqali qo'shilgan bo'lsa",
    )
    phone_number = models.CharField(
        "Telefon",
        max_length=32,
        blank=True,
    )

    relationship = models.CharField(
        "Aloqa darajasi",
        max_length=20,
        choices=RelationshipType.choices,
        default=RelationshipType.FRIENDLY,
    )

    # AI tabrik uchun qo'shimcha (xotira, xarakter)
    personal_note = models.TextField(
        "Shaxsiy eslatma (AI uchun)",
        blank=True,
        help_text="Qiziq xotira yoki xarakter - AI matn yozish uchun",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Tug'ilgan kun kontakt"
        verbose_name_plural = "Tug'ilgan kun kontaktlar"
        ordering = ["name"]
        unique_together = [["owner", "name"]]

    def __str__(self):
        return f"{self.name} ({self.birthday})"


class BirthdayReminder(models.Model):
    """X-Soat eslatmasi - tug'ilgan kunga 1 kun qolganida 23:45 da."""

    contact = models.OneToOneField(
        BirthdayContact,
        on_delete=models.CASCADE,
        related_name="reminder",
    )
    notified_at = models.DateTimeField(
        "Eslatma yuborilgan vaqt",
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Tug'ilgan kun eslatmasi"
        verbose_name_plural = "Tug'ilgan kun eslatmalari"


class BirthdayGreeting(models.Model):
    """Yaratilgan AI tabrik (video/story)."""

    contact = models.ForeignKey(
        BirthdayContact,
        on_delete=models.CASCADE,
        related_name="greetings",
    )
    # AI yaratgan matn
    text_content = models.TextField("Matn", blank=True)
    # Shaxsiylashtirish uchun foydalanilgan note
    personal_note_used = models.TextField("Ishlatilgan xotira", blank=True)

    # Fayllar (media)
    video_file = models.FileField(
        "Video fayl",
        upload_to="greetings/%Y/%m/",
        blank=True,
        null=True,
    )
    audio_file = models.FileField(
        "Ovoz fayl",
        upload_to="greetings_audio/%Y/%m/",
        blank=True,
        null=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Tabrik"
        verbose_name_plural = "Tabriklar"
        ordering = ["-created_at"]
