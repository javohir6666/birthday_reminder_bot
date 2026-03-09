from rest_framework import serializers

from .models import BirthdayContact, RelationshipType


class BirthdayContactSerializer(serializers.ModelSerializer):
    relationship_display = serializers.SerializerMethodField()

    def get_relationship_display(self, obj):
        return obj.get_relationship_display()

    class Meta:
        model = BirthdayContact
        fields = [
            "id",
            "name",
            "birthday",
            "relationship",
            "relationship_display",
            "personal_note",
            "phone_number",
            "telegram_user_id",
            "created_at",
        ]
        read_only_fields = ["created_at"]


class BirthdayContactCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = BirthdayContact
        fields = ["name", "birthday", "relationship", "personal_note", "phone_number", "telegram_user_id"]

    def create(self, validated_data):
        validated_data["owner"] = self.context["request"].user
        return super().create(validated_data)


class BirthdayContactUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = BirthdayContact
        fields = ["name", "birthday", "relationship", "personal_note", "phone_number"]
