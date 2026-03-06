from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Chat, ChatMessage

@receiver(post_save, sender=ChatMessage)
def update_chat_updated_at(sender, instance, created, **kwargs):
    """
    Update the parent chat's updated_at timestamp whenever a new message is added.
    """
    if created:
        chat = instance.chat
        chat.save()  # This will update the updated_at field due to auto_now=True

@receiver(post_save, sender=Chat)
def send_chat_completion_email(sender, instance, created, **kwargs):
    """
    Send an email when a chat is marked as completed.
    """
    if not created and instance.is_completed and not instance.email_sent:
        # The email sending logic is handled in the view's complete action
        pass
