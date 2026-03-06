"""
Service for handling subscription plan changes.

This module provides functionality for upgrading, downgrading, and scheduling plan changes.
"""

import logging
import stripe
from datetime import datetime, timedelta
from django.utils import timezone
from django.contrib.auth import get_user_model

from .models import Subscription, Plan
from .services import StripeService
from .analytics import track_subscription_event

logger = logging.getLogger(__name__)

class PlanChangeService:
    """
    Service for handling subscription plan changes.
    """

    @staticmethod
    def change_plan(subscription, new_plan, user, proration_behavior='create_prorations',
                   effective_date=None, trial_period_days=None):
        """
        Change a subscription's plan.

        Args:
            subscription: The subscription to change
            new_plan: The new plan
            user: The user making the change
            proration_behavior: How to handle proration
            effective_date: When to apply the change (if None, apply immediately)
            trial_period_days: Number of days for trial period when upgrading

        Returns:
            dict: Response data with status and details
        """
        try:
            previous_plan = subscription.plan
            is_upgrade = new_plan.price > previous_plan.price
            event_type = 'upgraded' if is_upgrade else 'downgraded'

            # Check plan eligibility for downgrades
            if not is_upgrade:
                usage_compatible = PlanChangeService._check_downgrade_eligibility(subscription, new_plan)
                if not usage_compatible:
                    return {
                        'success': False,
                        'error': "Your current usage exceeds the limits of the selected plan.",
                        'details': "Please reduce your usage before downgrading, or choose a different plan."
                    }

            # If downgrading and no effective date is provided, apply at the end of the billing period
            if not is_upgrade and not effective_date and subscription.stripe_subscription_id:
                stripe_sub = stripe.Subscription.retrieve(subscription.stripe_subscription_id)
                effective_date = datetime.fromtimestamp(stripe_sub.current_period_end)

            metadata = {
                'plan_id': str(new_plan.id),
                'plan_name': new_plan.name,
                'previous_plan_id': str(previous_plan.id),
                'previous_plan_name': previous_plan.name,
                'change_type': event_type
            }

            # If an effective date is provided, schedule the change
            if effective_date:
                metadata['scheduled_change'] = 'true'
                metadata['effective_date'] = effective_date.isoformat()

                if subscription.stripe_subscription_id:
                    StripeService.update_subscription(
                        subscription_id=subscription.stripe_subscription_id,
                        price_id=new_plan.stripe_price_id,
                        proration_behavior=proration_behavior,
                        metadata=metadata,
                        cancel_at_period_end=False,
                        billing_cycle_anchor='unchanged'
                    )

                subscription.scheduled_plan_id = new_plan.id
                subscription.scheduled_change_date = effective_date
                subscription.save()

                track_subscription_event(
                    user=user,
                    event_type=f'scheduled_{event_type}',
                    subscription=subscription,
                    previous_plan=previous_plan,
                    new_plan=new_plan,
                    metadata={
                        'stripe_subscription_id': subscription.stripe_subscription_id,
                        'effective_date': effective_date.isoformat(),
                        'proration_behavior': proration_behavior
                    }
                )

                from .notifications import send_plan_change_scheduled_notification
                send_plan_change_scheduled_notification(
                    user=user,
                    subscription=subscription,
                    previous_plan=previous_plan,
                    new_plan=new_plan,
                    effective_date=effective_date,
                    is_upgrade=is_upgrade
                )

                return {
                    'success': True,
                    'message': f"Subscription {event_type} scheduled for {effective_date.strftime('%Y-%m-%d')}.",
                    'subscription': subscription,
                    'effective_date': effective_date.isoformat()
                }

            # For immediate changes
            else:
                if subscription.stripe_subscription_id:
                    StripeService.update_subscription(
                        subscription_id=subscription.stripe_subscription_id,
                        price_id=new_plan.stripe_price_id,
                        proration_behavior=proration_behavior,
                        metadata=metadata,
                        trial_period_days=trial_period_days if is_upgrade else None
                    )

                subscription.plan = new_plan

                if is_upgrade and trial_period_days:
                    subscription.trial_end = timezone.now() + timedelta(days=trial_period_days)
                    subscription.status = 'trialing'

                subscription.save()

                track_subscription_event(
                    user=user,
                    event_type=event_type,
                    subscription=subscription,
                    previous_plan=previous_plan,
                    new_plan=new_plan,
                    metadata={
                        'stripe_subscription_id': subscription.stripe_subscription_id,
                        'proration_behavior': proration_behavior,
                        'trial_period_days': trial_period_days
                    }
                )

                from .notifications import send_plan_changed_notification
                send_plan_changed_notification(
                    user=user,
                    subscription=subscription,
                    previous_plan=previous_plan,
                    is_upgrade=is_upgrade
                )

                return {
                    'success': True,
                    'message': f"Subscription successfully {event_type}.",
                    'subscription': subscription,
                    'trial_end': subscription.trial_end.isoformat() if trial_period_days else None
                }

        except Exception as e:
            logger.error(f"Error changing subscription plan: {str(e)}")
            return {
                'success': False,
                'error': f"Failed to change subscription plan: {str(e)}"
            }

    @staticmethod
    def cancel_scheduled_change(subscription, user):
        """
        Cancel a scheduled plan change.

        Args:
            subscription: The subscription with a scheduled change
            user: The user making the cancellation

        Returns:
            dict: Response data with status and details
        """
        try:
            if not subscription.scheduled_plan_id or not subscription.scheduled_change_date:
                return {
                    'success': False,
                    'error': "No scheduled plan change found."
                }

            try:
                scheduled_plan = Plan.objects.get(id=subscription.scheduled_plan_id)
            except Plan.DoesNotExist:
                return {
                    'success': False,
                    'error': "Scheduled plan not found."
                }

            if subscription.stripe_subscription_id:
                StripeService.update_subscription(
                    subscription_id=subscription.stripe_subscription_id,
                    price_id=subscription.plan.stripe_price_id,
                    metadata={
                        'scheduled_change_canceled': 'true',
                        'previous_scheduled_plan_id': str(scheduled_plan.id),
                        'previous_scheduled_plan_name': scheduled_plan.name,
                        'previous_scheduled_date': subscription.scheduled_change_date.isoformat()
                    }
                )

            track_subscription_event(
                user=user,
                event_type='scheduled_change_canceled',
                subscription=subscription,
                metadata={
                    'scheduled_plan_id': str(scheduled_plan.id),
                    'scheduled_plan_name': scheduled_plan.name,
                    'scheduled_date': subscription.scheduled_change_date.isoformat()
                }
            )

            scheduled_date = subscription.scheduled_change_date
            subscription.scheduled_plan_id = None
            subscription.scheduled_change_date = None
            subscription.save()

            from .notifications import send_plan_change_canceled_notification
            send_plan_change_canceled_notification(
                user=user,
                subscription=subscription,
                scheduled_plan=scheduled_plan,
                scheduled_date=scheduled_date
            )

            return {
                'success': True,
                'message': "Scheduled plan change canceled successfully.",
                'subscription': subscription
            }

        except Exception as e:
            logger.error(f"Error canceling scheduled plan change: {str(e)}")
            return {
                'success': False,
                'error': f"Failed to cancel scheduled plan change: {str(e)}"
            }

    @staticmethod
    def get_plan_comparison(current_plan, new_plan):
        """
        Get a comparison between two plans.

        Args:
            current_plan: The current plan
            new_plan: The plan to compare with

        Returns:
            dict: Comparison data
        """
        is_upgrade = new_plan.price > current_plan.price
        change_type = 'upgrade' if is_upgrade else 'downgrade'

        price_difference = new_plan.price - current_plan.price
        price_difference_percentage = (price_difference / current_plan.price * 100) if current_plan.price > 0 else 100

        current_features = current_plan.features if hasattr(current_plan, 'features') else {}
        new_features = new_plan.features if hasattr(new_plan, 'features') else {}

        feature_changes = {
            'added': [],
            'removed': [],
            'changed': []
        }

        # Example placeholder for feature changes
        if is_upgrade:
            if new_plan.name == 'Premium':
                feature_changes['added'] = ['Advanced analytics', 'Priority support', 'Custom branding']
            elif new_plan.name == 'Business':
                feature_changes['added'] = ['Team collaboration', 'API access', 'Dedicated account manager']
        else:
            if current_plan.name == 'Premium' and new_plan.name == 'Basic':
                feature_changes['removed'] = ['Advanced analytics', 'Priority support', 'Custom branding']
            elif current_plan.name == 'Business':
                feature_changes['removed'] = ['Team collaboration', 'API access', 'Dedicated account manager']

        return {
            'current_plan': {
                'id': current_plan.id,
                'name': current_plan.name,
                'price': current_plan.price,
                'billing_cycle': current_plan.billing_cycle
            },
            'new_plan': {
                'id': new_plan.id,
                'name': new_plan.name,
                'price': new_plan.price,
                'billing_cycle': new_plan.billing_cycle
            },
            'change_type': change_type,
            'billing_changes': {
                'current_amount': current_plan.price,
                'new_amount': new_plan.price,
                'difference': round(price_difference, 2),
                'difference_percentage': round(price_difference_percentage, 2)
            },
            'feature_changes': feature_changes
        }

    @staticmethod
    def _check_downgrade_eligibility(subscription, new_plan):
        """
        Check if the user's current usage is compatible with the new plan limits.

        Args:
            subscription: The current subscription
            new_plan: The plan the user wants to downgrade to

        Returns:
            bool: True if the downgrade is allowed, False otherwise
        """
        User = get_user_model()

        try:
            user = User.objects.get(id=subscription.user_id)
            if hasattr(user, 'storage_usage'):
                current_usage = user.storage_usage
            else:
                current_usage = 0

            if hasattr(new_plan, 'storage_limit'):
                new_plan_limit = new_plan.storage_limit
            elif hasattr(new_plan, 'features') and isinstance(new_plan.features, dict):
                new_plan_limit = new_plan.features.get('storage_limit', float('inf'))
            else:
                new_plan_limit = float('inf')

            return current_usage <= new_plan_limit

        except Exception as e:
            logger.error(f"Error checking downgrade eligibility: {str(e)}")
            # Default to allowing the downgrade if there's an error
            return True