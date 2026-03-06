"""
Analytics utilities for subscription data.

This module provides functionality for tracking and analyzing subscription events and metrics.
"""

import logging
from django.db import models
from django.utils import timezone
from django.conf import settings
from .models import Subscription, Plan

logger = logging.getLogger(__name__)

class SubscriptionEvent(models.Model):
    """
    Represents a subscription-related event for analytics purposes.
    """
    EVENT_TYPES = [
        ('created', 'Subscription Created'),
        ('renewed', 'Subscription Renewed'),
        ('upgraded', 'Subscription Upgraded'),
        ('downgraded', 'Subscription Downgraded'),
        ('canceled', 'Subscription Canceled'),
        ('payment_failed', 'Payment Failed'),
        ('payment_succeeded', 'Payment Succeeded'),
        ('payment_retry_scheduled', 'Payment Retry Scheduled'),
        ('trial_started', 'Trial Started'),
        ('trial_ended', 'Trial Ended'),
        ('status_changed', 'Status Changed'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='subscription_events', db_index=True)
    subscription = models.ForeignKey('Subscription', on_delete=models.SET_NULL, null=True, related_name='events', db_index=True)
    event_type = models.CharField(max_length=50, choices=EVENT_TYPES, db_index=True)
    previous_plan = models.ForeignKey('Plan', on_delete=models.SET_NULL, null=True, related_name='+')
    new_plan = models.ForeignKey('Plan', on_delete=models.SET_NULL, null=True, related_name='+')
    previous_status = models.CharField(max_length=20, null=True, blank=True)
    new_status = models.CharField(max_length=20, null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['subscription', '-created_at']),
            models.Index(fields=['event_type', '-created_at']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.get_event_type_display()} - {self.created_at}"

def track_subscription_event(user, event_type, subscription=None, previous_plan=None, new_plan=None, 
                            previous_status=None, new_status=None, metadata=None):
    """
    Track a subscription event for analytics.

    Args:
        user: The user associated with the event
        event_type: The type of event (from SubscriptionEvent.EVENT_TYPES)
        subscription: The subscription object (optional)
        previous_plan: The previous plan (for upgrade/downgrade events)
        new_plan: The new plan (for upgrade/downgrade events)
        previous_status: The previous subscription status (for status change events)
        new_status: The new subscription status (for status change events)
        metadata: Additional data to store with the event

    Returns:
        SubscriptionEvent: The created event object
    """
    try:
        event = SubscriptionEvent.objects.create(
            user=user,
            subscription=subscription,
            event_type=event_type,
            previous_plan=previous_plan,
            new_plan=new_plan,
            previous_status=previous_status,
            new_status=new_status,
            metadata=metadata or {}
        )
        logger.info(f"Tracked subscription event: {event_type} for user {user.username}")
        return event
    except Exception as e:
        logger.error(f"Failed to track subscription event: {str(e)}")
        return None

def get_subscription_metrics(start_date=None, end_date=None):
    """
    Get subscription metrics for the specified date range.

    Args:
        start_date: The start date for the metrics (default: 30 days ago)
        end_date: The end date for the metrics (default: now)

    Returns:
        dict: A dictionary containing subscription metrics
    """
    from django.db.models import Q, Count, Avg, Sum, F, ExpressionWrapper, fields
    from django.db.models.functions import TruncMonth, TruncWeek, TruncDay

    if not end_date:
        end_date = timezone.now()
    if not start_date:
        start_date = end_date - timezone.timedelta(days=30)

    # Get events in the date range
    events = SubscriptionEvent.objects.filter(
        created_at__gte=start_date,
        created_at__lte=end_date
    )

    # Calculate metrics
    metrics = {
        'new_subscriptions': events.filter(event_type='created').count(),
        'upgrades': events.filter(event_type='upgraded').count(),
        'downgrades': events.filter(event_type='downgraded').count(),
        'cancellations': events.filter(event_type='canceled').count(),
        'failed_payments': events.filter(event_type='payment_failed').count(),
        'successful_payments': events.filter(event_type='payment_succeeded').count(),
        'trials_started': events.filter(event_type='trial_started').count(),
        'trials_ended': events.filter(event_type='trial_ended').count(),
        'period': {
            'start': start_date,
            'end': end_date,
        }
    }

    # Add plan distribution
    active_subscriptions = Subscription.objects.filter(status='active')
    plan_distribution = {}
    for plan in Plan.objects.filter(is_active=True):
        count = active_subscriptions.filter(plan=plan).count()
        plan_distribution[plan.name] = count

    metrics['plan_distribution'] = plan_distribution

    # Calculate retention metrics
    previous_period_start = start_date - timezone.timedelta(days=(end_date - start_date).days)
    previous_period_end = start_date

    # Subscriptions active at the start of the previous period
    prev_active_subs = Subscription.objects.filter(
        Q(start_date__lte=previous_period_start),
        Q(end_date__gte=previous_period_start) | Q(end_date__isnull=True)
    )

    # Subscriptions from previous period that are still active
    retained_subs = prev_active_subs.filter(
        Q(end_date__gte=end_date) | Q(end_date__isnull=True),
        status='active'
    )

    # Calculate retention rate
    retention_rate = (retained_subs.count() / prev_active_subs.count() * 100) if prev_active_subs.count() > 0 else 0
    metrics['retention_rate'] = round(retention_rate, 2)

    # Calculate churn rate (already in analytics_views.py, but adding here for completeness)
    start_active = Subscription.objects.filter(
        Q(start_date__lte=start_date),
        Q(end_date__gte=start_date) | Q(end_date__isnull=True)
    ).count()

    canceled = events.filter(event_type='canceled').count()
    churn_rate = (canceled / start_active) * 100 if start_active > 0 else 0
    metrics['churn_rate'] = round(churn_rate, 2)

    # Calculate trial conversion rate
    trials_ended_count = events.filter(event_type='trial_ended').count()
    converted_trials = events.filter(
        event_type='trial_ended',
        subscription__status='active'
    ).count()

    trial_conversion_rate = (converted_trials / trials_ended_count * 100) if trials_ended_count > 0 else 0
    metrics['trial_conversion_rate'] = round(trial_conversion_rate, 2)

    # Calculate average revenue per user (ARPU)
    total_revenue = 0
    for plan_name, count in metrics['plan_distribution'].items():
        try:
            plan = Plan.objects.get(name=plan_name)
            if plan.billing_cycle == 'yearly':
                total_revenue += (plan.price / 12) * count  # Monthly equivalent
            else:
                total_revenue += plan.price * count
        except Plan.DoesNotExist:
            continue

    active_users_count = active_subscriptions.count()
    arpu = total_revenue / active_users_count if active_users_count > 0 else 0
    metrics['arpu'] = round(arpu, 2)

    # Calculate lifetime value (LTV) - simplified calculation
    average_subscription_months = 12  # Assumption: average subscription lasts 1 year
    metrics['ltv'] = round(arpu * average_subscription_months, 2)

    # Add growth metrics
    previous_period_metrics = get_subscription_metrics(previous_period_start, previous_period_end)

    # Calculate growth rates
    growth_metrics = {}
    for key in ['new_subscriptions', 'upgrades', 'downgrades', 'cancellations']:
        prev_value = previous_period_metrics.get(key, 0)
        current_value = metrics.get(key, 0)
        growth = ((current_value - prev_value) / prev_value * 100) if prev_value > 0 else 0
        growth_metrics[f'{key}_growth'] = round(growth, 2)

    metrics['growth'] = growth_metrics

    # Add cohort analysis
    # Group subscriptions by month of creation
    cohort_data = {}

    # Get all subscriptions created in the last 12 months
    cohort_start = end_date - timezone.timedelta(days=365)
    cohort_subscriptions = Subscription.objects.filter(
        start_date__gte=cohort_start,
        start_date__lte=end_date
    )

    # Group by month
    cohorts = cohort_subscriptions.annotate(
        cohort=TruncMonth('start_date')
    ).values('cohort').annotate(
        count=Count('id')
    ).order_by('cohort')

    for cohort in cohorts:
        cohort_date = cohort['cohort']
        cohort_key = cohort_date.strftime('%Y-%m')

        # Calculate retention for each month after the cohort
        retention_data = []
        cohort_users = Subscription.objects.filter(
            start_date__year=cohort_date.year,
            start_date__month=cohort_date.month
        ).values_list('user_id', flat=True)

        total_users = len(cohort_users)

        # Calculate retention for each month after the cohort
        for i in range(1, 13):  # Up to 12 months
            month_date = cohort_date + timezone.timedelta(days=30*i)
            if month_date > end_date:
                break

            # Users still active after i months
            active_users = Subscription.objects.filter(
                user_id__in=cohort_users,
                status='active',
                end_date__gte=month_date
            ).count()

            retention_pct = (active_users / total_users * 100) if total_users > 0 else 0
            retention_data.append({
                'month': i,
                'active_users': active_users,
                'retention_rate': round(retention_pct, 2)
            })

        cohort_data[cohort_key] = {
            'initial_count': cohort['count'],
            'retention': retention_data
        }

    metrics['cohort_analysis'] = cohort_data

    # Add subscription lifecycle analysis
    lifecycle_data = {
        'average_subscription_length': 0,
        'upgrade_time': 0,
        'time_to_churn': 0,
        'reactivation_rate': 0
    }

    # Calculate average subscription length (for completed subscriptions)
    completed_subs = Subscription.objects.filter(
        status__in=['canceled', 'expired'],
        end_date__isnull=False
    )

    if completed_subs.exists():
        # Calculate the average duration in days
        duration_expression = ExpressionWrapper(
            F('end_date') - F('start_date'),
            output_field=fields.DurationField()
        )
        avg_duration = completed_subs.annotate(
            duration=duration_expression
        ).aggregate(avg_duration=Avg('duration'))['avg_duration']

        if avg_duration:
            lifecycle_data['average_subscription_length'] = avg_duration.days

    # Calculate average time to upgrade
    upgrade_events = SubscriptionEvent.objects.filter(event_type='upgraded')
    if upgrade_events.exists():
        # For each upgrade, find the time since subscription creation
        upgrade_times = []
        for event in upgrade_events:
            if event.subscription:
                days_to_upgrade = (event.created_at - event.subscription.start_date).days
                if days_to_upgrade >= 0:  # Sanity check
                    upgrade_times.append(days_to_upgrade)

        if upgrade_times:
            lifecycle_data['upgrade_time'] = sum(upgrade_times) / len(upgrade_times)

    # Calculate average time to churn
    churn_events = SubscriptionEvent.objects.filter(event_type='canceled')
    if churn_events.exists():
        # For each cancellation, find the time since subscription creation
        churn_times = []
        for event in churn_events:
            if event.subscription:
                days_to_churn = (event.created_at - event.subscription.start_date).days
                if days_to_churn >= 0:  # Sanity check
                    churn_times.append(days_to_churn)

        if churn_times:
            lifecycle_data['time_to_churn'] = sum(churn_times) / len(churn_times)

    # Calculate reactivation rate
    # Users who canceled and then resubscribed
    canceled_user_ids = SubscriptionEvent.objects.filter(
        event_type='canceled',
        created_at__gte=start_date - timezone.timedelta(days=180),  # Look back 6 months
        created_at__lte=end_date
    ).values_list('user_id', flat=True).distinct()

    reactivated_user_ids = SubscriptionEvent.objects.filter(
        event_type='created',
        user_id__in=canceled_user_ids,
        created_at__gte=start_date,
        created_at__lte=end_date
    ).values_list('user_id', flat=True).distinct()

    if canceled_user_ids:
        reactivation_rate = (len(reactivated_user_ids) / len(canceled_user_ids) * 100)
        lifecycle_data['reactivation_rate'] = round(reactivation_rate, 2)

    metrics['lifecycle_analysis'] = lifecycle_data

    # Add detailed revenue analytics
    revenue_data = {
        'mrr': 0,  # Monthly Recurring Revenue
        'arr': 0,  # Annual Recurring Revenue
        'mrr_growth': 0,
        'revenue_by_plan': {},
        'revenue_trend': []
    }

    # Calculate MRR
    mrr = 0
    revenue_by_plan = {}

    for plan in Plan.objects.filter(is_active=True):
        plan_subs_count = active_subscriptions.filter(plan=plan).count()

        # Calculate monthly revenue for this plan
        if plan.billing_cycle == 'yearly':
            plan_mrr = (plan.price / 12) * plan_subs_count
        else:
            plan_mrr = plan.price * plan_subs_count

        mrr += plan_mrr
        revenue_by_plan[plan.name] = round(plan_mrr, 2)

    revenue_data['mrr'] = round(mrr, 2)
    revenue_data['arr'] = round(mrr * 12, 2)
    revenue_data['revenue_by_plan'] = revenue_by_plan

    # Calculate MRR growth
    previous_month_start = end_date - timezone.timedelta(days=60)
    previous_month_end = end_date - timezone.timedelta(days=30)

    previous_month_active = Subscription.objects.filter(
        Q(start_date__lte=previous_month_end),
        Q(end_date__gte=previous_month_end) | Q(end_date__isnull=True),
        status='active'
    )

    previous_mrr = 0
    for plan in Plan.objects.filter(is_active=True):
        plan_subs_count = previous_month_active.filter(plan=plan).count()

        if plan.billing_cycle == 'yearly':
            previous_mrr += (plan.price / 12) * plan_subs_count
        else:
            previous_mrr += plan.price * plan_subs_count

    if previous_mrr > 0:
        mrr_growth = ((mrr - previous_mrr) / previous_mrr * 100)
        revenue_data['mrr_growth'] = round(mrr_growth, 2)

    # Calculate revenue trend (last 6 months)
    trend_start = end_date - timezone.timedelta(days=180)
    monthly_revenue = []

    for i in range(6):
        month_end = end_date - timezone.timedelta(days=30*i)
        month_start = month_end - timezone.timedelta(days=30)

        month_active = Subscription.objects.filter(
            Q(start_date__lte=month_end),
            Q(end_date__gte=month_end) | Q(end_date__isnull=True),
            status='active'
        )

        month_mrr = 0
        for plan in Plan.objects.filter(is_active=True):
            plan_subs_count = month_active.filter(plan=plan).count()

            if plan.billing_cycle == 'yearly':
                month_mrr += (plan.price / 12) * plan_subs_count
            else:
                month_mrr += plan.price * plan_subs_count

        monthly_revenue.append({
            'month': month_end.strftime('%Y-%m'),
            'mrr': round(month_mrr, 2)
        })

    revenue_data['revenue_trend'] = list(reversed(monthly_revenue))
    metrics['revenue_analytics'] = revenue_data

    # Add user segmentation
    user_segments = {
        'by_plan_tier': {},
        'by_subscription_age': {
            'new': 0,        # < 30 days
            'growing': 0,    # 30-90 days
            'established': 0,  # 90-365 days
            'loyal': 0       # > 365 days
        },
        'by_behavior': {
            'upgraders': 0,  # Users who upgraded
            'downgraders': 0,  # Users who downgraded
            'at_risk': 0,    # Users with failed payments
            'stable': 0      # Users with no changes
        }
    }

    # Segment by plan tier
    for plan in Plan.objects.filter(is_active=True):
        count = active_subscriptions.filter(plan=plan).count()
        user_segments['by_plan_tier'][plan.name] = count

    # Segment by subscription age
    thirty_days_ago = end_date - timezone.timedelta(days=30)
    ninety_days_ago = end_date - timezone.timedelta(days=90)
    one_year_ago = end_date - timezone.timedelta(days=365)

    user_segments['by_subscription_age']['new'] = active_subscriptions.filter(
        start_date__gte=thirty_days_ago
    ).count()

    user_segments['by_subscription_age']['growing'] = active_subscriptions.filter(
        start_date__lt=thirty_days_ago,
        start_date__gte=ninety_days_ago
    ).count()

    user_segments['by_subscription_age']['established'] = active_subscriptions.filter(
        start_date__lt=ninety_days_ago,
        start_date__gte=one_year_ago
    ).count()

    user_segments['by_subscription_age']['loyal'] = active_subscriptions.filter(
        start_date__lt=one_year_ago
    ).count()

    # Segment by behavior
    upgrader_user_ids = events.filter(
        event_type='upgraded',
        created_at__gte=start_date,
        created_at__lte=end_date
    ).values_list('user_id', flat=True).distinct()

    downgrader_user_ids = events.filter(
        event_type='downgraded',
        created_at__gte=start_date,
        created_at__lte=end_date
    ).values_list('user_id', flat=True).distinct()

    at_risk_user_ids = events.filter(
        event_type='payment_failed',
        created_at__gte=start_date,
        created_at__lte=end_date
    ).values_list('user_id', flat=True).distinct()

    # Users with active subscriptions who haven't upgraded, downgraded, or had payment failures
    stable_user_ids = active_subscriptions.exclude(
        user_id__in=list(upgrader_user_ids) + list(downgrader_user_ids) + list(at_risk_user_ids)
    ).values_list('user_id', flat=True).distinct()

    user_segments['by_behavior']['upgraders'] = len(upgrader_user_ids)
    user_segments['by_behavior']['downgraders'] = len(downgrader_user_ids)
    user_segments['by_behavior']['at_risk'] = len(at_risk_user_ids)
    user_segments['by_behavior']['stable'] = len(stable_user_ids)

    metrics['user_segments'] = user_segments

    return metrics
