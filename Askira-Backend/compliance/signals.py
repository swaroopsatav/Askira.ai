import logging
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
# from chats.models import ChatMessage
from forum.models import Thread, Reply
from .content_moderation import ContentModerationService

logger = logging.getLogger(__name__)
content_moderation_service = ContentModerationService()

# @receiver(post_save, sender=ChatMessage)
def moderate_chat_message(sender, instance, created, **kwargs):
    """
    Signal handler to moderate chat messages after they are created or updated.
    
    Args:
        sender: The model class (ChatMessage)
        instance: The actual instance being saved
        created: Boolean indicating if this is a new instance
    """
    # Only moderate user messages, not assistant messages
    if instance.sender == 'user' or instance.role == 'user':
        try:
            result = content_moderation_service.moderate_chat_message(instance)
            
            if not result['is_safe']:
                logger.warning(
                    f"Chat message {instance.message_id} flagged for moderation. "
                    f"Score: {result['score']}, Issues: {', '.join(result['issues'])}"
                )
        except Exception as e:
            logger.error(f"Error moderating chat message {instance.message_id}: {str(e)}")

@receiver(post_save, sender=Thread)
def moderate_forum_thread(sender, instance, created, **kwargs):
    """
    Signal handler to moderate forum threads after they are created or updated.
    
    Args:
        sender: The model class (Thread)
        instance: The actual instance being saved
        created: Boolean indicating if this is a new instance
    """
    # Skip moderation if auto-moderation is disabled
    if not getattr(settings, 'ENABLE_AUTO_MODERATION', True):
        return
    
    try:
        result = content_moderation_service.moderate_forum_thread(instance)
        
        if not result['is_safe']:
            logger.warning(
                f"Forum thread {instance.id} flagged for moderation. "
                f"Score: {result['score']}, Issues: {', '.join(result['issues'])}"
            )
    except Exception as e:
        logger.error(f"Error moderating forum thread {instance.id}: {str(e)}")

@receiver(post_save, sender=Reply)
def moderate_forum_reply(sender, instance, created, **kwargs):
    """
    Signal handler to moderate forum replies after they are created or updated.
    
    Args:
        sender: The model class (Reply)
        instance: The actual instance being saved
        created: Boolean indicating if this is a new instance
    """
    # Skip moderation if auto-moderation is disabled
    if not getattr(settings, 'ENABLE_AUTO_MODERATION', True):
        return
    
    try:
        result = content_moderation_service.moderate_forum_reply(instance)
        
        if not result['is_safe']:
            logger.warning(
                f"Forum reply {instance.id} flagged for moderation. "
                f"Score: {result['score']}, Issues: {', '.join(result['issues'])}"
            )
    except Exception as e:
        logger.error(f"Error moderating forum reply {instance.id}: {str(e)}")