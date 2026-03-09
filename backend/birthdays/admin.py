from django.contrib import admin
from .models import BirthdayContact, BirthdayGreeting, BirthdayReminder


@admin.register(BirthdayContact)
class BirthdayContactAdmin(admin.ModelAdmin):
    list_display = ["name", "owner", "birthday", "relationship", "created_at"]
    list_filter = ["relationship"]
    search_fields = ["name"]


@admin.register(BirthdayReminder)
class BirthdayReminderAdmin(admin.ModelAdmin):
    list_display = ["contact", "notified_at"]


@admin.register(BirthdayGreeting)
class BirthdayGreetingAdmin(admin.ModelAdmin):
    list_display = ["contact", "created_at"]
