"""
URLs for Gemini chat functionality.
"""
from django.urls import path
from . import views

app_name = 'gemini_chat'

urlpatterns = [
    path('chat/', views.GeminiChatView.as_view(), name='chat'),
    path('sessions/start/', views.StartChatSessionView.as_view(), name='start_session'),
    path('sessions/complete/', views.CompleteChatSessionView.as_view(), name='complete_session'),
    path('sessions/email-transcript/', views.EmailChatTranscriptView.as_view(), name='email_transcript'),
    
    # API endpoints only - Documentation will be added later
]
