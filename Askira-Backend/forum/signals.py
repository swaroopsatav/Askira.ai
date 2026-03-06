from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.conf import settings
from .models import Thread, Reply
from .auto_moderation import AutoModeration
import logging

logger = logging.getLogger(__name__)

# Initialize auto-moderation
auto_moderator = AutoModeration()

@receiver(post_save, sender=Thread)
def check_thread_content(sender, instance, created, **kwargs):
    """
    Signal handler to check thread content after creation or update
    
    Args:
        sender: The model class (Thread)
        instance: The actual thread instance
        created: Boolean indicating if this is a new thread
    """
    # Skip if auto-moderation is disabled
    if not getattr(settings, 'ENABLE_AUTO_MODERATION', True):
        return
        
    try:
        # Check the thread content
        result = auto_moderator.check_thread(instance)
        
        if result['action_taken']:
            logger.info(
                f"Auto-moderation on thread {instance.id}: "
                f"Score {result['score']}, Action: {result['action_taken']}"
            )
    except Exception as e:
        logger.error(f"Error in auto-moderation for thread {instance.id}: {str(e)}")

@receiver(post_save, sender=Reply)
def check_reply_content(sender, instance, created, **kwargs):
    """
    Signal handler to check reply content after creation or update
    
    Args:
        sender: The model class (Reply)
        instance: The actual reply instance
        created: Boolean indicating if this is a new reply
    """
    # Skip if auto-moderation is disabled
    if not getattr(settings, 'ENABLE_AUTO_MODERATION', True):
        return
        
    try:
        # Check the reply content
        result = auto_moderator.check_reply(instance)
        
        if result['action_taken']:
            logger.info(
                f"Auto-moderation on reply {instance.id}: "
                f"Score {result['score']}, Action: {result['action_taken']}"
            )
    except Exception as e:
        logger.error(f"Error in auto-moderation for reply {instance.id}: {str(e)}")