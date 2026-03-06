"""
Views for payment failures and refunds reports.
"""

import logging
from datetime import timedelta
from django.utils import timezone
from django.db.models import Q, Count, Sum
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Payment, Subscription

logger = logging.getLogger(__name__)

class PaymentFailuresRefundsReportView(APIView):
    """
    View for payment failures and refunds report.
    Only accessible to admin users.
    """
    permission_classes = [permissions.IsAdminUser]

    def get(self, request, *args, **kwargs):
        """
        Get payment failures and refunds report data.

        Query parameters:
        - period: The time period for the report in days (default: 30)
        - start_date: The start date for the report (format: YYYY-MM-DD)
        - end_date: The end date for the report (format: YYYY-MM-DD)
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

            # Default to last 30 days if no dates provided
            if not end_date:
                end_date = timezone.now()
            if not start_date:
                start_date = end_date - timedelta(days=30)

            # Get payments in the date range
            payments = Payment.objects.filter(
                created_at__gte=start_date,
                created_at__lte=end_date
            )

            # Get failed payments
            failed_payments = payments.filter(status='failed')

            # Get refunded payments
            refunded_payments = payments.filter(status='refunded')

            # Calculate metrics
            report = {
                'period': {
                    'start': start_date,
                    'end': end_date,
                },
                'failed_payments': {
                    'count': failed_payments.count(),
                    'amount': failed_payments.aggregate(total=Sum('amount'))['total'] or 0,
                },
                'refunded_payments': {
                    'count': refunded_payments.count(),
                    'amount': refunded_payments.aggregate(total=Sum('amount'))['total'] or 0,
                },
            }

            # Add failure reasons and codes from metadata
            failure_reasons = {}
            failure_codes = {}

            for payment in failed_payments:
                # Extract failure reason from metadata or use a default
                reason = payment.metadata.get('message', 'Unknown reason') if hasattr(payment, 'metadata') and payment.metadata else 'Unknown reason'
                if reason not in failure_reasons:
                    failure_reasons[reason] = 0
                failure_reasons[reason] += 1

                # Extract failure code from metadata or use a default
                code = payment.metadata.get('code', 'Unknown code') if hasattr(payment, 'metadata') and payment.metadata else 'Unknown code'
                if code not in failure_codes:
                    failure_codes[code] = 0
                failure_codes[code] += 1

            # Convert to list of dictionaries for the report
            failure_reasons_list = [{'failure_reason': reason, 'count': count} 
                                   for reason, count in sorted(failure_reasons.items(), 
                                                              key=lambda x: x[1], 
                                                              reverse=True)]

            failure_codes_list = [{'failure_code': code, 'count': count} 
                                 for code, count in sorted(failure_codes.items(), 
                                                          key=lambda x: x[1], 
                                                          reverse=True)]

            report['failure_reasons'] = failure_reasons_list
            report['failure_codes'] = failure_codes_list

            # Add users with most failed payments
            users_with_failed_payments = failed_payments.values(
                'user__id', 'user__username', 'user__email'
            ).annotate(
                count=Count('id')
            ).order_by('-count')[:10]

            report['users_with_failed_payments'] = list(users_with_failed_payments)

            # Add subscriptions with most failed payments
            subscriptions_with_failed_payments = failed_payments.filter(
                subscription__isnull=False
            ).values(
                'subscription__id', 'subscription__plan__name'
            ).annotate(
                count=Count('id')
            ).order_by('-count')[:10]

            report['subscriptions_with_failed_payments'] = list(subscriptions_with_failed_payments)

            # Add recent failed payments
            recent_failed_payments = []
            for payment in failed_payments.order_by('-created_at')[:10]:
                payment_data = {
                    'id': payment.id,
                    'user_username': payment.user.username if payment.user else None,
                    'amount': payment.amount,
                    'currency': payment.currency,
                    'created_at': payment.created_at,
                    'subscription_plan_name': payment.subscription.plan.name if payment.subscription and hasattr(payment.subscription, 'plan') else None,
                }

                # Add failure details from metadata if available
                if hasattr(payment, 'metadata') and payment.metadata:
                    payment_data['failure_reason'] = payment.metadata.get('message', 'Unknown reason')
                    payment_data['failure_code'] = payment.metadata.get('code', 'Unknown code')
                else:
                    payment_data['failure_reason'] = 'Unknown reason'
                    payment_data['failure_code'] = 'Unknown code'

                recent_failed_payments.append(payment_data)

            report['recent_failed_payments'] = list(recent_failed_payments)

            # Add recent refunded payments
            recent_refunded_payments = []
            for payment in refunded_payments.order_by('-created_at')[:10]:
                payment_data = {
                    'id': payment.id,
                    'user_username': payment.user.username if payment.user else None,
                    'amount': payment.amount,
                    'currency': payment.currency,
                    'created_at': payment.created_at,
                    'subscription_plan_name': payment.subscription.plan.name if payment.subscription and hasattr(payment.subscription, 'plan') else None,
                }

                recent_refunded_payments.append(payment_data)

            report['recent_refunded_payments'] = list(recent_refunded_payments)

            # Add failure trend (by day)
            failure_trend = []
            refund_trend = []

            for i in range((end_date - start_date).days + 1):
                day = start_date + timedelta(days=i)
                day_end = day.replace(hour=23, minute=59, second=59)

                day_failed = failed_payments.filter(
                    created_at__gte=day,
                    created_at__lte=day_end
                ).count()

                day_refunded = refunded_payments.filter(
                    created_at__gte=day,
                    created_at__lte=day_end
                ).count()

                failure_trend.append({
                    'date': day.strftime('%Y-%m-%d'),
                    'count': day_failed
                })

                refund_trend.append({
                    'date': day.strftime('%Y-%m-%d'),
                    'count': day_refunded
                })

            report['failure_trend'] = failure_trend
            report['refund_trend'] = refund_trend

            # Calculate recovery metrics
            recovered_subscriptions = 0
            for subscription_id in failed_payments.values_list('subscription_id', flat=True).distinct():
                if subscription_id:
                    # Check if subscription had a failed payment but is now active
                    subscription = Subscription.objects.filter(id=subscription_id, status='active').first()
                    if subscription:
                        recovered_subscriptions += 1

            report['recovery'] = {
                'recovered_subscriptions': recovered_subscriptions,
                'recovery_rate': (recovered_subscriptions / failed_payments.values('subscription_id').distinct().count() * 100) 
                                if failed_payments.values('subscription_id').distinct().count() > 0 else 0
            }

            return Response(report)
        except Exception as e:
            logger.error(f"Error generating payment failures/refunds report: {str(e)}")
            return Response(
                {"error": f"Failed to generate report: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
