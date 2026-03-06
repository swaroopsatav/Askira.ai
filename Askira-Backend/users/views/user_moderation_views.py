from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import View
from django.utils import timezone
from datetime import timedelta

from ..models import User
from forum.moderation import ModerationService
from users.views.user_management_views import AdminRequiredMixin


class UserBanView(AdminRequiredMixin, View):
    """
    View for banning a user by an administrator.
    """
    def get(self, request, *args, **kwargs):
        user = get_object_or_404(User, pk=kwargs.get('pk'))
        
        # Default ban duration is 7 days
        end_date = timezone.now() + timedelta(days=7)
        
        # Get ban duration from query params if provided
        if 'duration' in request.GET:
            try:
                days = int(request.GET.get('duration'))
                if days > 0:
                    end_date = timezone.now() + timedelta(days=days)
                elif days == 0:  # Permanent ban
                    end_date = None
            except ValueError:
                pass
                
        reason = request.GET.get('reason', 'Administrative action')
        details = request.GET.get('details', '')
        
        success, result = ModerationService.ban_user(
            user_id=user.id,
            moderator=request.user,
            reason=reason,
            end_date=end_date,
            details=details
        )
        
        if success:
            messages.success(request, f'User {user.username} has been banned successfully.')
        else:
            messages.error(request, f'Failed to ban user: {result}')
            
        return redirect('user_management_list')


class UserUnbanView(AdminRequiredMixin, View):
    """
    View for unbanning a user by an administrator.
    """
    def get(self, request, *args, **kwargs):
        user = get_object_or_404(User, pk=kwargs.get('pk'))
        reason = request.GET.get('reason', 'Administrative action')
        
        success, result = ModerationService.unban_user(
            user_id=user.id,
            moderator=request.user,
            reason=reason
        )
        
        if success:
            messages.success(request, f'User {user.username} has been unbanned successfully.')
        else:
            messages.error(request, f'Failed to unban user: {result}')
            
        return redirect('user_management_list')