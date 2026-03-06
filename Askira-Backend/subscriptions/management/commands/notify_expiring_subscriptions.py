"""
Management command to send notifications for subscriptions that are about to expire.
"""

import logging
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db.models import Q

from subscriptions.models import Subscription
from subscriptions.notifications import send_subscription_expiring_notification

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Send notifications for subscriptions that are about to expire'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=7,
            help='Number of days before expiration to send notifications (default: 7)'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Perform a dry run without sending actual notifications'
        )

    def handle(self, *args, **options):
        days_before = options['days']
        dry_run = options['dry_run']
        
        self.stdout.write(f"Looking for subscriptions expiring in {days_before} days...")
        
        # Calculate the target date range
        target_date = timezone.now() + timedelta(days=days_before)
        date_min = target_date.replace(hour=0, minute=0, second=0, microsecond=0)
        date_max = target_date.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        # Find subscriptions that are about to expire
        expiring_subscriptions = Subscription.objects.filter(
            Q(end_date__range=(date_min, date_max)) |
            Q(current_period_end__range=(date_min, date_max)),
            status='active',
            cancel_at_period_end=True
        )
        
        self.stdout.write(f"Found {expiring_subscriptions.count()} subscriptions expiring in {days_before} days")
        
        # Also find subscriptions that will auto-renew but should be notified
        auto_renew_subscriptions = Subscription.objects.filter(
            Q(end_date__range=(date_min, date_max)) |
            Q(current_period_end__range=(date_min, date_max)),
            status='active',
            cancel_at_period_end=False
        )
        
        self.stdout.write(f"Found {auto_renew_subscriptions.count()} subscriptions that will auto-renew in {days_before} days")
        
        # Send notifications for expiring subscriptions
        notification_count = 0
        for subscription in expiring_subscriptions:
            try:
                if not dry_run:
                    send_subscription_expiring_notification(
                        user=subscription.user,
                        subscription=subscription,
                        days_left=days_before
                    )
                    
                    # Track the event for analytics
                    from subscriptions.analytics import track_subscription_event
                    track_subscription_event(
                        user=subscription.user,
                        event_type='status_changed',
                        subscription=subscription,
                        metadata={
                            'notification_type': 'expiring',
                            'days_left': days_before
                        }
                    )
                    
                notification_count += 1
                self.stdout.write(f"Notified user {subscription.user.username} about expiring subscription {subscription.id}")
            except Exception as e:
                logger.error(f"Error sending notification for subscription {subscription.id}: {str(e)}")
        
        # Send reminder notifications for auto-renewing subscriptions
        for subscription in auto_renew_subscriptions:
            try:
                if not dry_run:
                    # For auto-renewing subscriptions, we might want to use a different template
                    # or modify the existing one to indicate it will auto-renew
                    send_subscription_expiring_notification(
                        user=subscription.user,
                        subscription=subscription,
                        days_left=days_before
                    )
                    
                    # Track the event for analytics
                    from subscriptions.analytics import track_subscription_event
                    track_subscription_event(
                        user=subscription.user,
                        event_type='status_changed',
                        subscription=subscription,
                        metadata={
                            'notification_type': 'renewal_reminder',
                            'days_left': days_before
                        }
                    )
                    
                notification_count += 1
                self.stdout.write(f"Notified user {subscription.user.username} about upcoming renewal for subscription {subscription.id}")
            except Exception as e:
                logger.error(f"Error sending notification for subscription {subscription.id}: {str(e)}")
        
        if dry_run:
            self.stdout.write(self.style.SUCCESS(f"Dry run completed. Would have sent {notification_count} notifications."))
        else:
            self.stdout.write(self.style.SUCCESS(f"Successfully sent {notification_count} notifications."))