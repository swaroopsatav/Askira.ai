"""
Views for subscription plan comparison.
"""

from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import F
from django.db import transaction
from .models import Plan

class PlanComparisonView(LoginRequiredMixin, TemplateView):
    """
    View for comparing different subscription plans.
    """
    template_name = 'subscriptions/plan_comparison.html'

    def get_context_data(self, **kwargs):
        """
        Get context data for the plan comparison template.
        """
        context = super().get_context_data(**kwargs)

        # Get all active plans
        plans = Plan.objects.filter(is_active=True).order_by('price')

        # Filter plans by user type if specified
        user_type = self.request.GET.get('user_type', None)
        if user_type:
            plans = plans.filter(user_type__in=[user_type, 'all'])

        # Filter plans by billing cycle if specified
        billing_cycle = self.request.GET.get('billing_cycle', None)
        if billing_cycle:
            plans = plans.filter(billing_cycle=billing_cycle)

        # Get all unique feature keys across all plans
        all_features = set()
        for plan in plans:
            all_features.update(plan.features.keys())

        # Determine the "Best Value" plan
        plans_list = list(plans)
        if plans_list:
            # For yearly plans, calculate the monthly equivalent price
            for plan in plans_list:
                if plan.billing_cycle == 'yearly':
                    plan.monthly_equivalent = plan.price / 12
                else:
                    plan.monthly_equivalent = plan.price

            # Sort plans by monthly equivalent price and feature count
            plans_list.sort(key=lambda p: (p.monthly_equivalent / max(1, len(p.features)), -len(p.features)))

        context['plans'] = plans_list
        context['all_features'] = sorted(list(all_features))
        context['user_type'] = user_type or 'all'
        context['billing_cycle'] = billing_cycle or 'monthly'

        return context

    def get(self, request, *args, **kwargs):
        """
        Handle GET request and update the best value plan in the database.
        """
        # Update the best value plan in the database
        self.update_best_value_plans()
        return super().get(request, *args, **kwargs)

    @transaction.atomic
    def update_best_value_plans(self):
        """
        Update the best value plan for each combination of user_type and billing_cycle.
        """
        # Get filter parameters
        user_type = self.request.GET.get('user_type', None)
        billing_cycle = self.request.GET.get('billing_cycle', None)

        # Reset all is_best_value flags first
        Plan.objects.filter(is_active=True).update(is_best_value=False)

        # Process each combination of user_type and billing_cycle
        user_types = ['all', 'student']
        billing_cycles = ['monthly', 'yearly']

        # If filters are applied, only process the selected combination
        if user_type:
            user_types = [user_type]
        if billing_cycle:
            billing_cycles = [billing_cycle]

        for ut in user_types:
            for bc in billing_cycles:
                # Get plans for this combination
                plans = Plan.objects.filter(
                    is_active=True,
                    user_type__in=[ut, 'all'],
                    billing_cycle=bc
                )

                # Calculate best value
                best_value_plan = None
                best_value_score = float('inf')

                for plan in plans:
                    # Calculate monthly equivalent price
                    monthly_price = plan.price / 12 if bc == 'yearly' else plan.price

                    # Calculate value score (lower is better)
                    feature_count = len(plan.features)
                    if feature_count == 0:
                        feature_count = 1  # Avoid division by zero

                    value_score = monthly_price / feature_count

                    # Update best value plan if this one is better
                    if value_score < best_value_score:
                        best_value_score = value_score
                        best_value_plan = plan

                # Mark the best value plan
                if best_value_plan:
                    best_value_plan.is_best_value = True
                    best_value_plan.save()
