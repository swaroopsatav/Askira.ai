from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ChatViewSet, MessageView
from .views_csrf import get_csrf_token
from . import views

router = DefaultRouter()
router.register(r'chats', ChatViewSet, basename='chat')

urlpatterns = [
    path('', include(router.urls)),
    path('chats/<int:chat_id>/messages/', MessageView.as_view(), name='chat-messages'),
    path('csrf/', get_csrf_token, name='get-csrf-token'),
]
