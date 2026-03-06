"""
Admin-specific views for managing subscriptions and payments.
"""

from django.views.generic import ListView, DetailView, UpdateView, CreateView
from django.contrib.auth.mixins import UserPassesTestMixin
from django.urls import reverse_lazy
from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from django.utils import timezone

from .models import Subscription, Payment, Plan
from users.models import User

class AdminRequiredMixin(UserPassesTestMixin):
    """
    Mixin to ensure only admin users can access the view.
    """
    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_admin()

class SubscriptionAdminListView(AdminRequiredMixin, ListView):
    """
    View for administrators to list all subscriptions.
    """
    model = Subscription
    template_name = 'subscriptions/admin/subscription_list.html'
    context_object_name = 'subscriptions'
    paginate_by = 20
    
    def get_queryset(self):
        """
        Get all subscriptions, with optional filtering.
        """
        queryset = Subscription.objects.all().select_related('user', 'plan').order_by('-created_at')
        
        # Filter by status if provided
        status_filter = self.request.GET.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
            
        # Filter by user if provided
        user_filter = self.request.GET.get('user')
        if user_filter:
            queryset = queryset.filter(user__username__icontains=user_filter)
            
        # Filter by plan if provided
        plan_filter = self.request.GET.get('plan')
        if plan_filter:
            queryset = queryset.filter(plan__id=plan_filter)
            
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['plans'] = Plan.objects.all()
        context['status_choices'] = dict(Subscription.STATUS_CHOICES)
        return context

class SubscriptionAdminDetailView(AdminRequiredMixin, DetailView):
    """
    View for administrators to view subscription details.
    """
    model = Subscription
    template_name = 'subscriptions/admin/subscription_detail.html'
    context_object_name = 'subscription'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        subscription = self.get_object()
        context['payments'] = Payment.objects.filter(subscription=subscription).order_by('-created_at')
        return context

class SubscriptionAdminUpdateView(AdminRequiredMixin, UpdateView):
    """
    View for administrators to update subscription details.
    """
    model = Subscription
    template_name = 'subscriptions/admin/subscription_form.html'
    fields = ['plan', 'status', 'end_date', 'custom_amount']
    
    def get_success_url(self):
        return reverse_lazy('subscription-admin-detail', kwargs={'pk': self.object.pk})
    
    def form_valid(self, form):
        messages.success(self.request, 'Subscription updated successfully.')
        return super().form_valid(form)

class SubscriptionAdminCreateView(AdminRequiredMixin, CreateView):
    """
    View for administrators to create a subscription for a user.
    """
    model = Subscription
    template_name = 'subscriptions/admin/subscription_form.html'
    fields = ['user', 'plan', 'status', 'start_date', 'end_date', 'custom_amount']
    
    def get_success_url(self):
        return reverse_lazy('subscription-admin-detail', kwargs={'pk': self.object.pk})
    
    def form_valid(self, form):
        messages.success(self.request, 'Subscription created successfully.')
        return super().form_valid(form)

class PaymentAdminListView(AdminRequiredMixin, ListView):
    """
    View for administrators to list all payments.
    """
    model = Payment
    template_name = 'subscriptions/admin/payment_list.html'
    context_object_name = 'payments'
    paginate_by = 20
    
    def get_queryset(self):
        """
        Get all payments, with optional filtering.
        """
        queryset = Payment.objects.all().select_related('user', 'subscription').order_by('-created_at')
        
        # Filter by status if provided
        status_filter = self.request.GET.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
            
        # Filter by user if provided
        user_filter = self.request.GET.get('user')
        if user_filter:
            queryset = queryset.filter(user__username__icontains=user_filter)
            
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status_choices'] = dict(Payment.STATUS_CHOICES)
        return context

class PaymentAdminDetailView(AdminRequiredMixin, DetailView):
    """
    View for administrators to view payment details.
    """
    model = Payment
    template_name = 'subscriptions/admin/payment_detail.html'
    context_object_name = 'payment'