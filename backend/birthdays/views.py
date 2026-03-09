from rest_framework import status
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView, get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import BirthdayContact, BirthdayGreeting, RelationshipType
from .serializers import (
    BirthdayContactCreateSerializer,
    BirthdayContactSerializer,
)


class BirthdayContactViewSet(RetrieveUpdateDestroyAPIView):
    """Bitta kontaktni o'qish, yangilash, o'chirish."""

    serializer_class = BirthdayContactSerializer

    def get_queryset(self):
        return BirthdayContact.objects.filter(owner=self.request.user)


class BirthdayContactListCreateView(ListCreateAPIView):
    """Ro'yxat va qo'shish."""

    def get_serializer_class(self):
        if self.request.method == "POST":
            return BirthdayContactCreateSerializer
        return BirthdayContactSerializer

    def get_queryset(self):
        return BirthdayContact.objects.filter(owner=self.request.user)


class RelationshipChoicesView(APIView):
    """Aloqa darajalari ro'yxati (bot inline tugmalari uchun)."""

    def get(self, request):
        choices = [
            {"value": c[0], "label": c[1]}
            for c in RelationshipType.choices
        ]
        return Response(choices)


class CreateGreetingView(APIView):
    """AI tabrik yaratish - matn, TTS, video."""

    def post(self, request, pk):
        contact = get_object_or_404(BirthdayContact, pk=pk, owner=request.user)
        personal_note = request.data.get("personal_note", "")
        lang = request.user.language_code or "uz"

        from .services.ai_greeting import generate_greeting_text, text_to_speech, create_video_story
        from django.conf import settings
        import tempfile
        import os

        text = generate_greeting_text(
            contact_name=contact.name,
            relationship=contact.relationship,
            personal_note=personal_note,
            lang=lang,
        )

        greeting = BirthdayGreeting.objects.create(
            contact=contact,
            text_content=text,
            personal_note_used=personal_note,
        )

        with tempfile.TemporaryDirectory() as tmp:
            audio_path = os.path.join(tmp, "audio.mp3")
            video_path = os.path.join(tmp, "story.mp4")
            if text_to_speech(text, audio_path, lang):
                if create_video_story(text, audio_path, video_path):
                    from django.core.files import File
                    with open(video_path, "rb") as f:
                        greeting.video_file.save("story.mp4", File(f))

        return Response({
            "id": greeting.id,
            "text": text,
            "video_url": greeting.video_file.url if greeting.video_file else None,
        })


class AIGiftView(APIView):
    """AI sovg'a maslahatchisi."""

    def post(self, request):
        person = request.data.get("person", "")
        budget = request.data.get("budget", "")
        interests = request.data.get("interests", "")
        lang = request.user.language_code or "uz"

        from .services.ai_gift import suggest_gifts

        result = suggest_gifts(
            person_description=person,
            budget=budget,
            interests=interests,
            lang=lang,
        )
        return Response({"suggestions": result})
