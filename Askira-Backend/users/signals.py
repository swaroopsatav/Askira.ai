from django.db.models.signals import post_save, pre_delete
from django.dispatch import receiver
from django.core.exceptions import ObjectDoesNotExist

# Import the User model directly to avoid circular imports
from django.contrib.auth import get_user_model

# Register signals
@receiver(post_save, sender=get_user_model())
def create_user_profile(sender, instance, created, **kwargs):
    """
    Signal handler to perform actions when a new user is created.
    Args:
        sender: The model class that sent the signal
        instance: The actual instance being saved
        created: Boolean; True if a new record was created
        **kwargs: Additional keyword arguments
    """
    try:
        if created:
            # Perform any additional setup needed for new users
            pass
    except Exception as e:
        # Log the error but don't break user creation
        print(f"Error in create_user_profile signal: {str(e)}")

@receiver(pre_delete, sender=get_user_model())
def cleanup_user_data(sender, instance, **kwargs):
    """
    Signal handler to clean up user data before user deletion.
    Args:
        sender: The model class that sent the signal
        instance: The actual instance being deleted
        **kwargs: Additional keyword arguments
    """
    try:
        # Clean up any user-related data before deletion
        pass
    except ObjectDoesNotExist:
        # Silently pass if related objects are already deleted
        pass
    except Exception as e:
        # Log other errors but allow deletion to continue
        print(f"Error in cleanup_user_data signal: {str(e)}")
