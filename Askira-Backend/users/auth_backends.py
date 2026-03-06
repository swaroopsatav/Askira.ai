from django.contrib.auth.backends import ModelBackend
from django.utils import timezone
from forum.models import UserBan

class BanCheckingModelBackend(ModelBackend):
    """
    Custom authentication backend that checks if a user is banned before authenticating.
    """
    def authenticate(self, request, username=None, password=None, **kwargs):
        # First, authenticate the user using the standard ModelBackend
        user = super().authenticate(request, username=username, password=password, **kwargs)

        # If authentication failed or user is None, return None
        if user is None:
            return None

        # Check if the user has any active bans
        active_ban = UserBan.objects.filter(
            user=user,
            is_active=True
        ).filter(
            # Either the ban is permanent (end_date is None) or the end_date is in the future
            end_date__isnull=True
        ).first()

        # If there's an active ban with no end date (permanent ban), deny authentication
        if active_ban and active_ban.end_date is None:
            return None

        # Check for temporary bans that haven't expired
        active_temp_ban = UserBan.objects.filter(
            user=user,
            is_active=True,
            end_date__gt=timezone.now()
        ).first()

        # If there's an active temporary ban that hasn't expired, deny authentication
        if active_temp_ban:
            return None

        # If no active bans, return the authenticated user
        return user
