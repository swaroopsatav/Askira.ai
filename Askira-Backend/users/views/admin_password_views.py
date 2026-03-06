from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404
from django.views.generic import View, FormView
from django.urls import reverse_lazy
from django.utils import timezone
import string
import random

from ..models import User
from ..forms import PasswordChangeForm
from users.views.user_management_views import AdminRequiredMixin


class AdminPasswordResetView(AdminRequiredMixin, View):
    """
    View for admin to reset a user's password.
    This generates a random password and resets the user's password immediately.
    """
    def get(self, request, *args, **kwargs):
        user = get_object_or_404(User, pk=kwargs.get('pk'))
        
        # Generate a random password
        new_password = self._generate_secure_password()
        
        # Set the new password
        user.set_password(new_password)
        user.password_changed_at = timezone.now()
        user.save(update_fields=['password', 'password_changed_at', 'password_history'])
        
        # Add success message with the new password
        messages.success(
            request, 
            f'Password for {user.username} has been reset. New password: {new_password}'
        )
        
        return redirect('user_management_list')
    
    def _generate_secure_password(self, length=12):
        """Generate a secure random password"""
        characters = string.ascii_letters + string.digits + string.punctuation
        # Ensure at least one of each type of character
        password = [
            random.choice(string.ascii_lowercase),
            random.choice(string.ascii_uppercase),
            random.choice(string.digits),
            random.choice('!@#$%^&*()_+-=[]{}|;:,.<>?')
        ]
        # Fill the rest with random characters
        password.extend(random.choice(characters) for _ in range(length - 4))
        # Shuffle the password
        random.shuffle(password)
        return ''.join(password)


class AdminPasswordChangeView(AdminRequiredMixin, FormView):
    """
    View for admin to set a specific password for a user.
    """
    template_name = 'users/admin_password_change.html'
    form_class = PasswordChangeForm
    success_url = reverse_lazy('user_management_list')
    
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # Remove current_password field as admin doesn't need to provide it
        if 'current_password' in form.fields:
            del form.fields['current_password']
        return form
    
    def form_valid(self, form):
        user_id = self.kwargs.get('pk')
        user = get_object_or_404(User, pk=user_id)
        
        # Set the new password
        new_password = form.cleaned_data.get('new_password')
        user.set_password(new_password)
        user.password_changed_at = timezone.now()
        user.save(update_fields=['password', 'password_changed_at', 'password_history'])
        
        messages.success(self.request, f'Password for {user.username} has been changed successfully.')
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_id = self.kwargs.get('pk')
        user = get_object_or_404(User, pk=user_id)
        context['user'] = user
        return context