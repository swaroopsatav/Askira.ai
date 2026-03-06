from django.db import models
from django.conf import settings


class ChatSession(models.Model):
    session_id = models.CharField(max_length=100, unique=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, related_name='gemini_chat_sessions')
    created_at = models.DateTimeField(auto_now_add=True)
    completed = models.BooleanField(default=False)
    last_activity = models.DateTimeField(auto_now=True, null=True, blank=True)

    def __str__(self):
        return f"ChatSession {self.session_id}"


class ChatMessage(models.Model):
    SENDER_CHOICES = (
        ('user', 'User'),
        ('model', 'Model'),  # Matches Gemini's role terminology
    )

    session = models.ForeignKey(ChatSession, related_name='messages', on_delete=models.CASCADE)
    sender = models.CharField(max_length=10, choices=SENDER_CHOICES)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.timestamp}] {self.sender.capitalize()}: {self.message[:50]}"
