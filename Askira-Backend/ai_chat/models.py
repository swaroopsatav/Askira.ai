from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.conf import settings
import json
import logging

logger = logging.getLogger(__name__)
User = get_user_model()

class Chat(models.Model):
    """
    Represents a chat conversation between a user and the AI assistant.
    """
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='chats',
        help_text=_("The user who owns this chat")
    )
    title = models.CharField(
        _("Chat Title"),
        max_length=200, 
        default='New Chat',
        help_text=_("Title of the chat conversation")
    )
    created_at = models.DateTimeField(
        _("Created At"),
        default=timezone.now,
        help_text=_("When the chat was created")
    )
    updated_at = models.DateTimeField(
        _("Last Updated"),
        auto_now=True,
        help_text=_("When the chat was last updated")
    )
    is_completed = models.BooleanField(
        _("Is Completed"),
        default=False,
        help_text=_("Whether the chat has been marked as completed")
    )
    email_sent = models.BooleanField(
        _("Email Sent"),
        default=False,
        help_text=_("Whether a summary email has been sent for this chat")
    )
    metadata = models.JSONField(
        _("Metadata"),
        default=dict,
        blank=True,
        help_text=_("Additional metadata for the chat")
    )

    class Meta:
        verbose_name = _("Chat")
        verbose_name_plural = _("Chats")
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['user', 'updated_at']),
            models.Index(fields=['is_completed']),
        ]

    def __str__(self):
        return f"{self.user.email}'s chat: {self.title}"
    
    def get_message_count(self):
        """Return the number of messages in this chat."""
        return self.messages.count()
    
    def get_last_message(self):
        """Return the most recent message in this chat."""
        return self.messages.order_by('-created_at').first()
    
    def mark_completed(self, save=True):
        """Mark this chat as completed."""
        self.is_completed = True
        if save:
            self.save(update_fields=['is_completed', 'updated_at'])
    
    def update_metadata(self, data, save=True):
        """Update metadata with the provided dictionary."""
        if not isinstance(data, dict):
            raise ValueError("Metadata must be a dictionary")
        self.metadata.update(data)
        if save:
            self.save(update_fields=['metadata', 'updated_at'])


class ChatMessage(models.Model):
    """
    Represents a single message in a chat conversation.
    Can be from either the user or the AI assistant.
    """
    class Role(models.TextChoices):
        USER = 'user', _('User')
        ASSISTANT = 'assistant', _('Assistant')
        SYSTEM = 'system', _('System')
    
    chat = models.ForeignKey(
        Chat,
        on_delete=models.CASCADE,
        related_name='messages',
        help_text=_("The chat this message belongs to")
    )
    role = models.CharField(
        _("Role"),
        max_length=10,
        choices=Role.choices,
        help_text=_("The role of the message sender")
    )
    content = models.TextField(
        _("Content"),
        help_text=_("The message content")
    )
    created_at = models.DateTimeField(
        _("Created At"),
        auto_now_add=True,
        help_text=_("When the message was created")
    )
    metadata = models.JSONField(
        _("Metadata"),
        default=dict,
        blank=True,
        help_text=_("Additional metadata for the message (tokens, model, etc.)")
    )

    class Meta:
        verbose_name = _("Chat Message")
        verbose_name_plural = _("Chat Messages")
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['chat', 'created_at']),
            models.Index(fields=['role']),
        ]

    def __str__(self):
        return f"{self.role}: {self.content[:50]}{'...' if len(self.content) > 50 else ''}"
    
    def update_metadata(self, data, save=True):
        """Update metadata with the provided dictionary."""
        if not isinstance(data, dict):
            raise ValueError("Metadata must be a dictionary")
        self.metadata.update(data)
        if save:
            self.save(update_fields=['metadata'])
    
    def get_formatted_created_at(self):
        """Return a formatted string of the creation time."""
        return self.created_at.strftime('%Y-%m-%d %H:%M:%S')
    
    def to_dict(self):
        """Convert the message to a dictionary for API responses."""
        return {
            'id': self.id,
            'role': self.role,
            'content': self.content,
            'created_at': self.get_formatted_created_at(),
            **self.metadata
        }
