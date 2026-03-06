"""
Notification utilities for subscription events.

This module provides functionality for sending notifications about subscription events.
"""

import logging
import json
from django.conf import settings
from django.template.loader import render_to_string
from django.utils import timezone
from core.utils.email import send_email
from django.db import models
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType

logger = logging.getLogger(__name__)

class SubscriptionNotification(models.Model):
    """
    Model for storing in-app notifications related to subscriptions.
    """
    NOTIFICATION_TYPES = [
        ('subscription_created', 'Subscription Created'),
        ('subscription_renewed', 'Subscription Renewed'),
        ('plan_changed', 'Plan Changed'),
        ('plan_change_scheduled', 'Plan Change Scheduled'),
        ('plan_change_canceled', 'Plan Change Canceled'),
        ('payment_failed', 'Payment Failed'),
        ('subscription_canceled', 'Subscription Canceled'),
        ('subscription_expiring', 'Subscription Expiring'),
        ('trial_ending', 'Trial Ending'),
        ('payment_upcoming', 'Payment Upcoming'),
        ('subscription_status_updated', 'Subscription Status Updated'),
    ]

    NOTIFICATION_PRIORITIES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='subscription_notifications')
    notification_type = models.CharField(max_length=30, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    priority = models.CharField(max_length=10, choices=NOTIFICATION_PRIORITIES, default='medium')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    # Generic foreign key to the related object (subscription, payment, etc.)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, null=True, blank=True)
    object_id = models.PositiveIntegerField(null=True, blank=True)
    content_object = GenericForeignKey('content_type', 'object_id')

    # Additional data as JSON
    data = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['notification_type']),
            models.Index(fields=['is_read']),
        ]

    def __str__(self):
        return f"{self.get_notification_type_display()} for {self.user.username}"

    def mark_as_read(self):
        """Mark the notification as read"""
        self.is_read = True
        self.save(update_fields=['is_read'])

    @classmethod
    def create_notification(cls, user, notification_type, title, message, related_object=None, priority='medium', data=None):
        """
        Create a new notification

        Args:
            user: The user to notify
            notification_type: Type of notification (from NOTIFICATION_TYPES)
            title: Notification title
            message: Notification message
            related_object: Related object (subscription, payment, etc.)
            priority: Notification priority
            data: Additional data as dict

        Returns:
            The created notification
        """
        notification = cls(
            user=user,
            notification_type=notification_type,
            title=title,
            message=message,
            priority=priority,
            data=data or {}
        )

        if related_object:
            notification.content_type = ContentType.objects.get_for_model(related_object)
            notification.object_id = related_object.id

        notification.save()
        return notification

def send_subscription_created_notification(user, subscription):
    """
    Send a notification when a subscription is created.

    Args:
        user: The user who created the subscription
        subscription: The subscription object

    Returns:
        bool: Whether the email notification was sent successfully
    """
    subject = f"Welcome to {subscription.plan.name} Plan"

    context = {
        'user': user,
        'subscription': subscription,
        'plan': subscription.plan,
        'end_date': subscription.end_date or subscription.current_period_end,
        'site_name': settings.SITE_NAME,
        'support_email': settings.SUPPORT_EMAIL,
    }

    text_message = render_to_string('subscriptions/emails/subscription_created.txt', context)
    html_message = render_to_string('subscriptions/emails/subscription_created.html', context)

    # Send email notification
    success, error = send_email(
        subject=subject,
        message=text_message,
        from_email=None,  # Use default
        recipient_list=[user.email],
        html_message=html_message
    )

    if not success:
        logger.error(f"Failed to send subscription created email notification: {error}")

    # Create in-app notification
    try:
        notification_message = f"Your subscription to the {subscription.plan.name} plan has been activated. " \
                              f"You now have access to all the features included in this plan."

        # Add feature highlights if available
        features = getattr(subscription.plan, 'features', None)
        if features:
            feature_list = []
            for feature in features:
                feature_list.append(f"- {feature}")

            if feature_list:
                notification_message += "\n\nKey features include:\n" + "\n".join(feature_list)

        # Add billing information
        if subscription.current_period_end:
            notification_message += f"\n\nYour current billing period ends on {subscription.current_period_end.strftime('%B %d, %Y')}."

        # Create the notification
        SubscriptionNotification.create_notification(
            user=user,
            notification_type='subscription_created',
            title=f"Welcome to {subscription.plan.name} Plan",
            message=notification_message,
            related_object=subscription,
            priority='medium',
            data={
                'plan_id': str(subscription.plan.id),
                'plan_name': subscription.plan.name,
                'subscription_id': str(subscription.id),
                'end_date': subscription.end_date.isoformat() if subscription.end_date else None,
                'current_period_end': subscription.current_period_end.isoformat() if subscription.current_period_end else None,
            }
        )

        logger.info(f"Created in-app notification for subscription creation for user {user.username}")
    except Exception as e:
        logger.error(f"Failed to create in-app notification for subscription creation: {str(e)}")

    return success

def send_subscription_renewed_notification(user, subscription):
    """
    Send a notification when a subscription is renewed.

    Args:
        user: The subscription owner
        subscription: The subscription object
    """
    subject = f"Your {subscription.plan.name} Plan Has Been Renewed"

    context = {
        'user': user,
        'subscription': subscription,
        'plan': subscription.plan,
        'end_date': subscription.end_date or subscription.current_period_end,
        'site_name': settings.SITE_NAME,
        'support_email': settings.SUPPORT_EMAIL,
    }

    text_message = render_to_string('subscriptions/emails/subscription_renewed.txt', context)
    html_message = render_to_string('subscriptions/emails/subscription_renewed.html', context)

    success, error = send_email(
        subject=subject,
        message=text_message,
        from_email=None,  # Use default
        recipient_list=[user.email],
        html_message=html_message
    )

    if not success:
        logger.error(f"Failed to send subscription renewed notification: {error}")

    return success

def send_plan_changed_notification(user, subscription, previous_plan, is_upgrade):
    """
    Send a notification when a subscription plan is changed.

    Args:
        user: The subscription owner
        subscription: The subscription object
        previous_plan: The previous plan
        is_upgrade: Whether this was an upgrade or downgrade

    Returns:
        bool: Whether the email notification was sent successfully
    """
    change_type = "upgraded" if is_upgrade else "downgraded"
    subject = f"Your Subscription Has Been {change_type.title()}"

    context = {
        'user': user,
        'subscription': subscription,
        'plan': subscription.plan,
        'previous_plan': previous_plan,
        'is_upgrade': is_upgrade,
        'change_type': change_type,
        'end_date': subscription.end_date or subscription.current_period_end,
        'site_name': settings.SITE_NAME,
        'support_email': settings.SUPPORT_EMAIL,
    }

    text_message = render_to_string('subscriptions/emails/plan_changed.txt', context)
    html_message = render_to_string('subscriptions/emails/plan_changed.html', context)

    # Send email notification
    success, error = send_email(
        subject=subject,
        message=text_message,
        from_email=None,  # Use default
        recipient_list=[user.email],
        html_message=html_message
    )

    if not success:
        logger.error(f"Failed to send plan changed email notification: {error}")

    # Create in-app notification
    try:
        # Determine notification priority based on change type
        priority = 'high' if is_upgrade else 'medium'

        # Create notification message with detailed information
        if is_upgrade:
            notification_message = f"Your subscription has been upgraded from {previous_plan.name} to {subscription.plan.name}. "
            notification_message += f"You now have access to additional features and benefits."
        else:
            notification_message = f"Your subscription has been downgraded from {previous_plan.name} to {subscription.plan.name}. "
            notification_message += f"Some features may no longer be available."

        # Add feature comparison
        current_features = getattr(subscription.plan, 'features', [])
        previous_features = getattr(previous_plan, 'features', [])

        # Find added and removed features
        if current_features and previous_features:
            added_features = [f for f in current_features if f not in previous_features]
            removed_features = [f for f in previous_features if f not in current_features]

            if added_features:
                notification_message += "\n\nNew features you now have access to:\n"
                for feature in added_features:
                    notification_message += f"- {feature}\n"

            if removed_features and not is_upgrade:
                notification_message += "\n\nFeatures you no longer have access to:\n"
                for feature in removed_features:
                    notification_message += f"- {feature}\n"

        # Add billing information
        price_diff = subscription.plan.price - previous_plan.price
        if price_diff != 0:
            if price_diff > 0:
                notification_message += f"\n\nYour subscription cost has increased by ${price_diff:.2f} per {subscription.plan.billing_cycle}."
            else:
                notification_message += f"\n\nYour subscription cost has decreased by ${abs(price_diff):.2f} per {subscription.plan.billing_cycle}."

        if subscription.current_period_end:
            notification_message += f"\n\nYour current billing period ends on {subscription.current_period_end.strftime('%B %d, %Y')}."

        # Create the notification
        SubscriptionNotification.create_notification(
            user=user,
            notification_type='plan_changed',
            title=f"Your Subscription Has Been {change_type.title()}",
            message=notification_message,
            related_object=subscription,
            priority=priority,
            data={
                'previous_plan_id': str(previous_plan.id),
                'previous_plan_name': previous_plan.name,
                'new_plan_id': str(subscription.plan.id),
                'new_plan_name': subscription.plan.name,
                'is_upgrade': is_upgrade,
                'price_difference': price_diff,
                'subscription_id': str(subscription.id),
                'current_period_end': subscription.current_period_end.isoformat() if subscription.current_period_end else None,
            }
        )

        logger.info(f"Created in-app notification for plan change for user {user.username}")
    except Exception as e:
        logger.error(f"Failed to create in-app notification for plan change: {str(e)}")

    return success

def send_payment_failed_notification(user, subscription, attempt_count=1):
    """
    Send a notification when a payment fails.

    Args:
        user: The subscription owner
        subscription: The subscription object
        attempt_count: The number of failed attempts

    Returns:
        bool: Whether the email notification was sent successfully
    """
    subject = f"Payment Failed for Your {subscription.plan.name} Plan"

    context = {
        'user': user,
        'subscription': subscription,
        'plan': subscription.plan,
        'attempt_count': attempt_count,
        'is_first_attempt': attempt_count == 1,
        'site_name': settings.SITE_NAME,
        'support_email': settings.SUPPORT_EMAIL,
    }

    text_message = render_to_string('subscriptions/emails/payment_failed.txt', context)
    html_message = render_to_string('subscriptions/emails/payment_failed.html', context)

    # Send email notification
    success, error = send_email(
        subject=subject,
        message=text_message,
        from_email=None,  # Use default
        recipient_list=[user.email],
        html_message=html_message
    )

    if not success:
        logger.error(f"Failed to send payment failed email notification: {error}")

    # Create in-app notification
    try:
        # Determine notification priority based on attempt count
        # First attempt is high, subsequent attempts are urgent
        priority = 'high' if attempt_count == 1 else 'urgent'

        # Create notification message with detailed information
        if attempt_count == 1:
            notification_message = f"We were unable to process your payment for the {subscription.plan.name} plan. "
            notification_message += "This could be due to insufficient funds, an expired card, or other payment issues."
        else:
            notification_message = f"URGENT: Your payment for the {subscription.plan.name} plan has failed {attempt_count} times. "
            notification_message += "Your subscription is at risk of being canceled if payment is not received soon."

        # Add action steps
        notification_message += "\n\nTo resolve this issue, please:"
        notification_message += "\n1. Check your payment method details"
        notification_message += "\n2. Ensure your card has sufficient funds"
        notification_message += "\n3. Update your payment information if necessary"

        # Add consequences based on attempt count
        if attempt_count == 1:
            notification_message += "\n\nWe will automatically retry your payment in the next few days. "
            notification_message += "No immediate action is required, but we recommend updating your payment information to avoid service interruption."
        elif attempt_count == 2:
            notification_message += "\n\nWe will make one final attempt to process your payment in the coming days. "
            notification_message += "Please update your payment information as soon as possible to avoid service interruption."
        else:
            notification_message += "\n\nThis is your final notice. If payment cannot be processed, your subscription will be canceled "
            notification_message += "and you will lose access to premium features."

        # Add support information
        notification_message += f"\n\nIf you need assistance, please contact our support team at {settings.SUPPORT_EMAIL}."

        # Create the notification
        SubscriptionNotification.create_notification(
            user=user,
            notification_type='payment_failed',
            title=f"Payment Failed for Your {subscription.plan.name} Plan",
            message=notification_message,
            related_object=subscription,
            priority=priority,
            data={
                'plan_id': str(subscription.plan.id),
                'plan_name': subscription.plan.name,
                'subscription_id': str(subscription.id),
                'attempt_count': attempt_count,
                'is_final_attempt': attempt_count >= 3,
            }
        )

        logger.info(f"Created in-app notification for payment failure for user {user.username}")
    except Exception as e:
        logger.error(f"Failed to create in-app notification for payment failure: {str(e)}")

    return success

def send_subscription_canceled_notification(user, subscription):
    """
    Send a notification when a subscription is canceled.

    Args:
        user: The subscription owner
        subscription: The subscription object
    """
    subject = f"Your {subscription.plan.name} Subscription Has Been Canceled"

    # Calculate the end date (either the end_date or current_period_end)
    end_date = subscription.end_date or subscription.current_period_end or timezone.now()

    context = {
        'user': user,
        'subscription': subscription,
        'plan': subscription.plan,
        'end_date': end_date,
        'site_name': settings.SITE_NAME,
        'support_email': settings.SUPPORT_EMAIL,
    }

    text_message = render_to_string('subscriptions/emails/subscription_canceled.txt', context)
    html_message = render_to_string('subscriptions/emails/subscription_canceled.html', context)

    success, error = send_email(
        subject=subject,
        message=text_message,
        from_email=None,  # Use default
        recipient_list=[user.email],
        html_message=html_message
    )

    if not success:
        logger.error(f"Failed to send subscription canceled notification: {error}")

    return success

def send_subscription_expiring_notification(user, subscription, days_left):
    """
    Send a notification when a subscription is about to expire.

    Args:
        user: The subscription owner
        subscription: The subscription object
        days_left: Number of days until expiration
    """
    subject = f"Your {subscription.plan.name} Subscription is Expiring Soon"

    context = {
        'user': user,
        'subscription': subscription,
        'plan': subscription.plan,
        'days_left': days_left,
        'end_date': subscription.end_date or subscription.current_period_end,
        'site_name': settings.SITE_NAME,
        'support_email': settings.SUPPORT_EMAIL,
    }

    text_message = render_to_string('subscriptions/emails/subscription_expiring.txt', context)
    html_message = render_to_string('subscriptions/emails/subscription_expiring.html', context)

    success, error = send_email(
        subject=subject,
        message=text_message,
        from_email=None,  # Use default
        recipient_list=[user.email],
        html_message=html_message
    )

    if not success:
        logger.error(f"Failed to send subscription expiring notification: {error}")

    # Create in-app notification
    try:
        # Determine notification priority based on days left
        priority = 'medium' if days_left > 3 else 'high'

        # Create notification message with detailed information
        notification_message = f"Your {subscription.plan.name} subscription will expire in {days_left} days. "

        if days_left <= 3:
            notification_message += "Please renew your subscription soon to avoid losing access to premium features."
        else:
            notification_message += "Consider renewing your subscription to maintain uninterrupted access to premium features."

        # Add renewal information
        notification_message += "\n\nTo renew your subscription:"
        notification_message += "\n1. Go to your account settings"
        notification_message += "\n2. Navigate to the subscriptions section"
        notification_message += "\n3. Click on 'Renew Subscription'"

        # Add expiration date
        end_date = subscription.end_date or subscription.current_period_end
        if end_date:
            notification_message += f"\n\nYour subscription will expire on {end_date.strftime('%B %d, %Y')}."

        # Create the notification
        SubscriptionNotification.create_notification(
            user=user,
            notification_type='subscription_expiring',
            title=f"Your {subscription.plan.name} Subscription is Expiring Soon",
            message=notification_message,
            related_object=subscription,
            priority=priority,
            data={
                'plan_id': str(subscription.plan.id),
                'plan_name': subscription.plan.name,
                'subscription_id': str(subscription.id),
                'days_left': days_left,
                'end_date': end_date.isoformat() if end_date else None,
            }
        )

        logger.info(f"Created in-app notification for expiring subscription for user {user.username}")
    except Exception as e:
        logger.error(f"Failed to create in-app notification for expiring subscription: {str(e)}")

    return success

def send_plan_change_scheduled_notification(user, subscription, previous_plan, new_plan, effective_date, is_upgrade):
    """
    Send a notification when a plan change is scheduled for a future date.

    Args:
        user: The subscription owner
        subscription: The subscription object
        previous_plan: The current plan
        new_plan: The plan that will be applied on the effective date
        effective_date: The date when the plan change will take effect
        is_upgrade: Whether this is an upgrade or downgrade

    Returns:
        bool: Whether the email notification was sent successfully
    """
    change_type = "upgrade" if is_upgrade else "downgrade"
    subject = f"Your Subscription {change_type.title()} Has Been Scheduled"

    context = {
        'user': user,
        'subscription': subscription,
        'current_plan': previous_plan,
        'new_plan': new_plan,
        'is_upgrade': is_upgrade,
        'change_type': change_type,
        'effective_date': effective_date,
        'site_name': settings.SITE_NAME,
        'support_email': settings.SUPPORT_EMAIL,
    }

    text_message = render_to_string('subscriptions/emails/plan_change_scheduled.txt', context)
    html_message = render_to_string('subscriptions/emails/plan_change_scheduled.html', context)

    # Send email notification
    success, error = send_email(
        subject=subject,
        message=text_message,
        from_email=None,  # Use default
        recipient_list=[user.email],
        html_message=html_message
    )

    if not success:
        logger.error(f"Failed to send plan change scheduled email notification: {error}")

    # Create in-app notification
    try:
        # Create notification message with detailed information
        notification_message = f"Your subscription {change_type} from {previous_plan.name} to {new_plan.name} "
        notification_message += f"has been scheduled for {effective_date.strftime('%B %d, %Y')}. "

        if is_upgrade:
            notification_message += "You will gain access to additional features and benefits on this date."
        else:
            notification_message += "Some features may no longer be available after this date."

        # Add feature comparison
        current_features = getattr(previous_plan, 'features', [])
        new_features = getattr(new_plan, 'features', [])

        # Find added and removed features
        if current_features and new_features:
            added_features = [f for f in new_features if f not in current_features]
            removed_features = [f for f in current_features if f not in new_features]

            if added_features and is_upgrade:
                notification_message += "\n\nNew features you will gain access to:\n"
                for feature in added_features:
                    notification_message += f"- {feature}\n"

            if removed_features and not is_upgrade:
                notification_message += "\n\nFeatures you will no longer have access to:\n"
                for feature in removed_features:
                    notification_message += f"- {feature}\n"

        # Add billing information
        price_diff = new_plan.price - previous_plan.price
        if price_diff != 0:
            if price_diff > 0:
                notification_message += f"\n\nYour subscription cost will increase by ${price_diff:.2f} per {new_plan.billing_cycle}."
            else:
                notification_message += f"\n\nYour subscription cost will decrease by ${abs(price_diff):.2f} per {new_plan.billing_cycle}."

        # Add cancellation information
        notification_message += "\n\nIf you wish to cancel this scheduled change, you can do so from your subscription settings page."

        # Create the notification
        SubscriptionNotification.create_notification(
            user=user,
            notification_type='plan_change_scheduled',
            title=f"Subscription {change_type.title()} Scheduled",
            message=notification_message,
            related_object=subscription,
            priority='medium',
            data={
                'current_plan_id': str(previous_plan.id),
                'current_plan_name': previous_plan.name,
                'new_plan_id': str(new_plan.id),
                'new_plan_name': new_plan.name,
                'is_upgrade': is_upgrade,
                'effective_date': effective_date.isoformat(),
                'price_difference': price_diff,
                'subscription_id': str(subscription.id),
            }
        )

        logger.info(f"Created in-app notification for scheduled plan change for user {user.username}")
    except Exception as e:
        logger.error(f"Failed to create in-app notification for scheduled plan change: {str(e)}")

    return success

def send_plan_change_canceled_notification(user, subscription, scheduled_plan, scheduled_date):
    """
    Send a notification when a scheduled plan change is canceled.

    Args:
        user: The subscription owner
        subscription: The subscription object
        scheduled_plan: The plan that was scheduled to be applied
        scheduled_date: The date when the plan change was scheduled to take effect

    Returns:
        bool: Whether the email notification was sent successfully
    """
    subject = "Your Scheduled Subscription Change Has Been Canceled"

    context = {
        'user': user,
        'subscription': subscription,
        'current_plan': subscription.plan,
        'scheduled_plan': scheduled_plan,
        'scheduled_date': scheduled_date,
        'site_name': settings.SITE_NAME,
        'support_email': settings.SUPPORT_EMAIL,
    }

    text_message = render_to_string('subscriptions/emails/plan_change_canceled.txt', context)
    html_message = render_to_string('subscriptions/emails/plan_change_canceled.html', context)

    # Send email notification
    success, error = send_email(
        subject=subject,
        message=text_message,
        from_email=None,  # Use default
        recipient_list=[user.email],
        html_message=html_message
    )

    if not success:
        logger.error(f"Failed to send plan change canceled email notification: {error}")

    # Create in-app notification
    try:
        # Create notification message with detailed information
        notification_message = f"Your scheduled subscription change from {subscription.plan.name} to {scheduled_plan.name} "
        notification_message += f"that was set to take effect on {scheduled_date.strftime('%B %d, %Y')} has been canceled. "
        notification_message += f"You will continue on your current {subscription.plan.name} plan with no changes."

        # Add current plan details
        notification_message += f"\n\nYour current plan ({subscription.plan.name}) details:"
        notification_message += f"\n- Price: ${subscription.plan.price:.2f} per {subscription.plan.billing_cycle}"

        # Add features if available
        current_features = getattr(subscription.plan, 'features', [])
        if current_features:
            notification_message += "\n- Features:"
            for feature in current_features:
                notification_message += f"\n  • {feature}"

        # Create the notification
        SubscriptionNotification.create_notification(
            user=user,
            notification_type='plan_change_canceled',
            title="Scheduled Subscription Change Canceled",
            message=notification_message,
            related_object=subscription,
            priority='medium',
            data={
                'current_plan_id': str(subscription.plan.id),
                'current_plan_name': subscription.plan.name,
                'scheduled_plan_id': str(scheduled_plan.id),
                'scheduled_plan_name': scheduled_plan.name,
                'scheduled_date': scheduled_date.isoformat(),
                'subscription_id': str(subscription.id),
            }
        )

        logger.info(f"Created in-app notification for canceled plan change for user {user.username}")
    except Exception as e:
        logger.error(f"Failed to create in-app notification for canceled plan change: {str(e)}")

    return success

def send_subscription_status_notification(user, subscription, previous_status, new_status):
    """
    Send a notification when a subscription status changes.

    Args:
        user: The subscription owner
        subscription: The subscription object
        previous_status: The previous status
        new_status: The new status

    Returns:
        bool: Whether the email notification was sent successfully
    """
    status_display = {
        'active': 'Active',
        'trialing': 'Trial',
        'past_due': 'Past Due',
        'canceled': 'Canceled',
        'unpaid': 'Unpaid',
        'incomplete': 'Incomplete',
        'incomplete_expired': 'Expired',
        'paused': 'Paused'
    }

    previous_status_display = status_display.get(previous_status, previous_status)
    new_status_display = status_display.get(new_status, new_status)

    subject = f"Your {subscription.plan.name} Subscription Status Has Changed"

    context = {
        'user': user,
        'subscription': subscription,
        'plan': subscription.plan,
        'previous_status': previous_status,
        'previous_status_display': previous_status_display,
        'new_status': new_status,
        'new_status_display': new_status_display,
        'site_name': settings.SITE_NAME,
        'support_email': settings.SUPPORT_EMAIL,
    }

    text_message = render_to_string('subscriptions/emails/subscription_status_changed.txt', context)
    html_message = render_to_string('subscriptions/emails/subscription_status_changed.html', context)

    # Send email notification
    success, error = send_email(
        subject=subject,
        message=text_message,
        from_email=None,  # Use default
        recipient_list=[user.email],
        html_message=html_message
    )

    if not success:
        logger.error(f"Failed to send subscription status changed email notification: {error}")

    # Create in-app notification
    try:
        # Determine notification priority based on status
        priority_map = {
            'active': 'medium',
            'trialing': 'medium',
            'past_due': 'high',
            'canceled': 'high',
            'unpaid': 'high',
            'incomplete': 'medium',
            'incomplete_expired': 'high',
            'paused': 'medium'
        }
        priority = priority_map.get(new_status, 'medium')

        # Create notification message with detailed information
        notification_message = f"Your {subscription.plan.name} subscription status has changed from "
        notification_message += f"{previous_status_display} to {new_status_display}. "

        # Add status-specific information
        if new_status == 'active':
            notification_message += "Your subscription is now active and you have full access to all plan features."
        elif new_status == 'trialing':
            trial_end = subscription.trial_end
            if trial_end:
                notification_message += f"Your trial will end on {trial_end.strftime('%B %d, %Y')}. "
            notification_message += "During your trial, you have full access to all plan features."
        elif new_status == 'past_due':
            notification_message += "We were unable to process your latest payment. "
            notification_message += "Please update your payment information to avoid service interruption."
        elif new_status == 'canceled':
            end_date = subscription.end_date or subscription.current_period_end
            if end_date:
                notification_message += f"Your subscription will end on {end_date.strftime('%B %d, %Y')}. "
            notification_message += "You will lose access to premium features after this date."
        elif new_status == 'unpaid':
            notification_message += "Your subscription has been marked as unpaid due to failed payment attempts. "
            notification_message += "Please update your payment information to restore access to premium features."
        elif new_status == 'paused':
            notification_message += "Your subscription has been temporarily paused. "
            notification_message += "You will have limited access to features during this time."

        # Add action steps based on status
        if new_status in ['past_due', 'unpaid']:
            notification_message += "\n\nTo resolve this issue, please:"
            notification_message += "\n1. Go to your account settings"
            notification_message += "\n2. Update your payment information"
            notification_message += "\n3. If needed, contact our support team for assistance"
        elif new_status == 'canceled':
            notification_message += "\n\nIf you wish to reactivate your subscription:"
            notification_message += "\n1. Go to your account settings"
            notification_message += "\n2. Navigate to the subscriptions section"
            notification_message += "\n3. Select a plan and complete the subscription process"

        # Create the notification
        SubscriptionNotification.create_notification(
            user=user,
            notification_type='subscription_status_updated',
            title=f"Subscription Status Changed to {new_status_display}",
            message=notification_message,
            related_object=subscription,
            priority=priority,
            data={
                'plan_id': str(subscription.plan.id),
                'plan_name': subscription.plan.name,
                'subscription_id': str(subscription.id),
                'previous_status': previous_status,
                'new_status': new_status,
            }
        )

        logger.info(f"Created in-app notification for subscription status change for user {user.username}")
    except Exception as e:
        logger.error(f"Failed to create in-app notification for subscription status change: {str(e)}")

    return success
