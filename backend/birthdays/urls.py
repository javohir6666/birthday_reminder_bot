from django.urls import path

from . import views

urlpatterns = [
    path("", views.BirthdayContactListCreateView.as_view(), name="contact-list-create"),
    path("relationship-choices/", views.RelationshipChoicesView.as_view(), name="relationship-choices"),
    path("<int:pk>/create-greeting/", views.CreateGreetingView.as_view(), name="create-greeting"),
    path("ai-gift/", views.AIGiftView.as_view(), name="ai-gift"),
    path("<int:pk>/", views.BirthdayContactViewSet.as_view(), name="contact-detail"),
]
