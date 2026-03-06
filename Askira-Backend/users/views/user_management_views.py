from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib import messages
from django.shortcuts import redirect
from ..models import User
from ..forms import CustomUserCreationForm, CustomUserChangeForm
from ..filters import UserFilter
from django_filters.views import FilterView

class AdminRequiredMixin(UserPassesTestMixin):
    """
    Mixin to ensure only admin users can access the view.
    """
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_admin()

class UserManagementListView(AdminRequiredMixin, FilterView):
    """
    View for listing users with management capabilities for administrators.
    Enhanced with comprehensive filtering and searching capabilities.
    """
    model = User
    template_name = 'users/user_management_list.html'
    context_object_name = 'users'
    paginate_by = 20
    filterset_class = UserFilter

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['role_choices'] = User.ROLE_CHOICES
        context['filter'] = self.filterset
        return context

class UserCreateView(AdminRequiredMixin, CreateView):
    """
    View for creating new users by administrators.
    """
    model = User
    form_class = CustomUserCreationForm
    template_name = 'users/user_form.html'
    success_url = reverse_lazy('user_management_list')

    def form_valid(self, form):
        messages.success(self.request, 'User created successfully.')
        return super().form_valid(form)

class UserUpdateView(AdminRequiredMixin, UpdateView):
    """
    View for updating existing users by administrators.
    Also handles quick actions like activate/deactivate.
    """
    model = User
    form_class = CustomUserChangeForm
    template_name = 'users/user_form.html'
    success_url = reverse_lazy('user_management_list')

    def get(self, request, *args, **kwargs):
        """
        Handle quick actions like activate/deactivate before showing the form.
        """
        user = self.get_object()

        # Handle activation/deactivation
        if 'activate' in request.GET and request.GET['activate'] == '1' and not user.is_active:
            user.is_active = True
            user.save(update_fields=['is_active'])
            messages.success(request, f'User {user.username} has been activated.')
            return redirect('user_management_list')

        if 'deactivate' in request.GET and request.GET['deactivate'] == '1' and user.is_active:
            user.is_active = False
            user.save(update_fields=['is_active'])
            messages.success(request, f'User {user.username} has been deactivated.')
            return redirect('user_management_list')

        return super().get(request, *args, **kwargs)

    def form_valid(self, form):
        messages.success(self.request, 'User updated successfully.')
        return super().form_valid(form)

class UserDeleteView(AdminRequiredMixin, DeleteView):
    """
    View for deleting users by administrators.
    """
    model = User
    template_name = 'users/user_confirm_delete.html'
    success_url = reverse_lazy('user_management_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'User deleted successfully.')
        return super().delete(request, *args, **kwargs)
