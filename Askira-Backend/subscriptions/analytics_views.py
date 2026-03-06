"""
Views for subscription analytics.
"""

import logging
from datetime import timedelta
from django.utils import timezone
from django.db.models import Q
from rest_framework import permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView

from .analytics import get_subscription_metrics, SubscriptionEvent
from .models import Subscription, Plan

logger = logging.getLogger(__name__)

class SubscriptionAnalyticsView(APIView):
    """
    View for subscription analytics dashboard data.
    """
    permission_classes = [permissions.IsAdminUser]

    def get(self, request, *args, **kwargs):
        """
        Get subscription analytics data.

        Query parameters:
        - period: The time period for the metrics (default: 30)
        - start_date: The start date for the metrics (format: YYYY-MM-DD)
        - end_date: The end date for the metrics (format: YYYY-MM-DD)
        """
        try:
            # Get query parameters
            period = request.query_params.get('period')
            start_date_str = request.query_params.get('start_date')
            end_date_str = request.query_params.get('end_date')

            # Parse dates
            end_date = None
            start_date = None

            if end_date_str:
                try:
                    end_date = timezone.datetime.strptime(end_date_str, '%Y-%m-%d')
                    end_date = timezone.make_aware(end_date)
                except ValueError:
                    return Response(
                        {"error": "Invalid end_date format. Use YYYY-MM-DD."},
                        status=status.HTTP_400_BAD_REQUEST
                    )

            if start_date_str:
                try:
                    start_date = timezone.datetime.strptime(start_date_str, '%Y-%m-%d')
                    start_date = timezone.make_aware(start_date)
                except ValueError:
                    return Response(
                        {"error": "Invalid start_date format. Use YYYY-MM-DD."},
                        status=status.HTTP_400_BAD_REQUEST
                    )

            # If period is provided and start_date is not, calculate start_date
            if not start_date and period:
                try:
                    days = int(period)
                    end_date = end_date or timezone.now()
                    start_date = end_date - timedelta(days=days)
                except ValueError:
                    return Response(
                        {"error": "Invalid period. Must be a number of days."},
                        status=status.HTTP_400_BAD_REQUEST
                    )

            # Get metrics
            metrics = get_subscription_metrics(start_date, end_date)

            # Add additional analytics data

            # Active subscriptions by plan
            active_subscriptions = Subscription.objects.filter(status='active')
            active_count = active_subscriptions.count()

            # Churn rate calculation
            if start_date and end_date:
                # Get subscriptions that were active at the start of the period
                start_active = Subscription.objects.filter(
                    Q(start_date__lte=start_date),
                    Q(end_date__gte=start_date) | Q(end_date__isnull=True)
                ).count()

                # Get subscriptions that were canceled during the period
                canceled = SubscriptionEvent.objects.filter(
                    event_type='canceled',
                    created_at__gte=start_date,
                    created_at__lte=end_date
                ).count()

                # Calculate churn rate
                churn_rate = (canceled / start_active) * 100 if start_active > 0 else 0
                metrics['churn_rate'] = round(churn_rate, 2)

            # Add active subscription count
            metrics['active_subscriptions'] = active_count

            # Add MRR (Monthly Recurring Revenue)
            mrr = 0
            for plan_name, count in metrics['plan_distribution'].items():
                try:
                    plan = Plan.objects.get(name=plan_name)
                    # Adjust for billing cycle
                    if plan.billing_cycle == 'yearly':
                        mrr += (plan.price / 12) * count
                    else:
                        mrr += plan.price * count
                except Plan.DoesNotExist:
                    continue

            metrics['mrr'] = round(mrr, 2)

            # Get recent events for the activity feed
            recent_events = SubscriptionEvent.objects.select_related('user', 'subscription', 'new_plan').order_by('-created_at')[:10]

            events_data = []
            for event in recent_events:
                events_data.append({
                    'id': event.id,
                    'user': event.user.username,
                    'event_type': event.get_event_type_display(),
                    'subscription_id': event.subscription.id if event.subscription else None,
                    'plan': event.new_plan.name if event.new_plan else None,
                    'created_at': event.created_at
                })

            metrics['recent_events'] = events_data

            return Response(metrics)
        except Exception as e:
            logger.error(f"Error getting subscription analytics: {str(e)}")
            return Response(
                {"error": f"Failed to get subscription analytics: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
