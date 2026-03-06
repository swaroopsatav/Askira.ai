"""
Views for subscription dashboard.
"""

from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.utils import timezone
from datetime import timedelta

from .analytics import get_subscription_metrics
from .models import Subscription, Plan, Payment

class SubscriptionDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    """
    Dashboard view for tracking active subscriptions and revenue.
    Only accessible to admin users.
    """
    template_name = 'subscriptions/dashboard.html'
    
    def test_func(self):
        """
        Ensure only admin users can access this view.
        """
        return self.request.user.is_staff
    
    def get_context_data(self, **kwargs):
        """
        Get context data for the dashboard template.
        """
        context = super().get_context_data(**kwargs)
        
        # Get query parameters for date range
        period = self.request.GET.get('period', '30')  # Default to 30 days
        try:
            days = int(period)
        except ValueError:
            days = 30
            
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)
        
        # Get subscription metrics
        metrics = get_subscription_metrics(start_date, end_date)
        
        # Add metrics to context
        context['metrics'] = metrics
        context['period'] = days
        context['start_date'] = start_date
        context['end_date'] = end_date
        
        # Add active subscriptions count
        active_subscriptions = Subscription.objects.filter(status='active')
        context['active_subscriptions_count'] = active_subscriptions.count()
        
        # Add plan distribution
        plan_distribution = {}
        for plan in Plan.objects.filter(is_active=True):
            count = active_subscriptions.filter(plan=plan).count()
            plan_distribution[plan.name] = count
        context['plan_distribution'] = plan_distribution
        
        # Add revenue data
        mrr = metrics.get('revenue_analytics', {}).get('mrr', 0)
        arr = metrics.get('revenue_analytics', {}).get('arr', 0)
        context['mrr'] = mrr
        context['arr'] = arr
        
        # Add recent payments
        recent_payments = Payment.objects.filter(
            status='succeeded'
        ).order_by('-created_at')[:10]
        context['recent_payments'] = recent_payments
        
        return context