"""
Views for editing user details, including password reset and subscription management.
"""

import logging
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
import os

from ..models import User
from ..serializers import DetailedUserProfileSerializer, PasswordResetConfirmSerializer
from ..throttles import SensitiveOperationRateThrottle, IPBasedRateThrottle
from ..utils import api_response
from subscriptions.models import Plan, Subscription
from subscriptions.plan_change_service import PlanChangeService

# Set up logging
logger = logging.getLogger(__name__)


class UserDetailsView(APIView):
    """
    View for editing user details, including password reset and subscription management.
    """
    permission_classes = [IsAuthenticated]
    throttle_classes = [SensitiveOperationRateThrottle, IPBasedRateThrottle]

    def get(self, request, *args, **kwargs):
        """
        Get the current user's details, including profile and subscription information.
        """
        user = request.user
        serializer = DetailedUserProfileSerializer(user)

        return Response(serializer.data)

    def patch(self, request, *args, **kwargs):
        """
        Update the current user's details.
        """
        user = request.user
        serializer = DetailedUserProfileSerializer(user, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserPasswordResetView(APIView):
    """
    View for resetting the current user's password.
    """
    permission_classes = [IsAuthenticated]
    throttle_classes = [SensitiveOperationRateThrottle, IPBasedRateThrottle]

    def post(self, request, *args, **kwargs):
        """
        Reset the current user's password.

        Request body:
            - current_password: The user's current password
            - new_password: The new password
        """
        current_password = request.data.get('current_password')
        new_password = request.data.get('new_password')

        if not current_password or not new_password:
            return api_response(
                message='Both current_password and new_password are required.',
                status_code=status.HTTP_400_BAD_REQUEST,
                success=False,
                request=request
            )

        user = request.user

        # Verify current password
        if not user.check_password(current_password):
            return api_response(
                message='Current password is incorrect.',
                status_code=status.HTTP_400_BAD_REQUEST,
                success=False,
                request=request
            )

        # Validate new password
        password_serializer = PasswordResetConfirmSerializer(data={'password': new_password, 'uidb64': '', 'token': ''})
        if not password_serializer.is_valid():
            return api_response(
                message='Invalid new password.',
                errors=password_serializer.errors.get('password', []),
                status_code=status.HTTP_400_BAD_REQUEST,
                success=False,
                request=request
            )

        # Check if the new password hash would be in the password history
        # We need to temporarily set the password to check its hash
        old_password_hash = user.password
        user.set_password(new_password)
        new_password_hash = user.password

        # Restore the old password hash
        user.password = old_password_hash

        # Check if the new password is in the history
        if user.is_password_in_history(new_password_hash):
            logger.warning(f"Password change attempt with password in history for user: {user.username} (ID: {user.id})")
            return api_response(
                message='You cannot reuse a previous password. Please choose a different password.',
                status_code=status.HTTP_400_BAD_REQUEST,
                success=False,
                request=request
            )

        # Set the new password
        user.set_password(new_password)
        # Update password_changed_at timestamp
        from django.utils import timezone
        user.password_changed_at = timezone.now()
        user.save(update_fields=['password', 'password_changed_at', 'password_history'])

        # Log the successful password change
        logger.info(f"Password changed successfully for user: {user.username} (ID: {user.id})")

        return api_response(
            message='Password has been changed successfully.',
            success=True,
            status_code=status.HTTP_200_OK,
            request=request
        )


class UserSubscriptionView(APIView):
    """
    View for managing the current user's subscription.
    """
    permission_classes = [IsAuthenticated]
    throttle_classes = [SensitiveOperationRateThrottle, IPBasedRateThrottle]

    def get(self, request, *args, **kwargs):
        """
        Get the current user's subscription information.
        """
        user = request.user
        subscription = user.get_active_subscription()

        if not subscription:
            return Response({
                'has_active_subscription': False,
                'subscription': None,
                'available_plans': self._get_available_plans()
            })

        return Response({
            'has_active_subscription': True,
            'subscription': {
                'id': subscription.id,
                'plan': {
                    'id': subscription.plan.id,
                    'name': subscription.plan.name,
                    'price': subscription.plan.price,
                    'currency': subscription.plan.currency,
                    'interval': subscription.plan.billing_cycle,
                    'features': subscription.plan.features
                },
                'status': subscription.status,
                'created_at': subscription.created_at,
                'current_period_start': subscription.current_period_start,
                'current_period_end': subscription.current_period_end,
                'cancel_at_period_end': subscription.cancel_at_period_end
            },
            'available_plans': self._get_available_plans()
        })

    def post(self, request, *args, **kwargs):
        """
        Update the current user's subscription.

        Request body:
            - plan_id: The ID of the new plan
            - effective_date: (optional) When to apply the change (ISO format date string)
        """
        user = request.user
        plan_id = request.data.get('plan_id')
        effective_date = request.data.get('effective_date')

        if not plan_id:
            return api_response(
                message='Plan ID is required.',
                status_code=status.HTTP_400_BAD_REQUEST,
                success=False,
                request=request
            )

        try:
            new_plan = Plan.objects.get(id=plan_id)
        except Plan.DoesNotExist:
            return api_response(
                message='Plan not found.',
                status_code=status.HTTP_404_NOT_FOUND,
                success=False,
                request=request
            )

        subscription = user.get_active_subscription()

        if not subscription:
            return api_response(
                message='No active subscription found.',
                status_code=status.HTTP_404_NOT_FOUND,
                success=False,
                request=request
            )

        # Use the PlanChangeService to handle the plan change
        result = PlanChangeService.change_plan(
            subscription=subscription,
            new_plan=new_plan,
            user=user,
            effective_date=effective_date
        )

        if result['success']:
            return api_response(
                message=result['message'],
                data={
                    'subscription': {
                        'id': subscription.id,
                        'plan': {
                            'id': subscription.plan.id,
                            'name': subscription.plan.name
                        },
                        'status': subscription.status
                    },
                    'effective_date': result.get('effective_date')
                },
                status_code=status.HTTP_200_OK,
                success=True,
                request=request
            )
        else:
            return api_response(
                message=result['error'],
                status_code=status.HTTP_400_BAD_REQUEST,
                success=False,
                request=request
            )

    def _get_available_plans(self):
        """
        Get a list of available subscription plans.
        """
        plans = Plan.objects.filter(is_active=True).order_by('price')
        return [
            {
                'id': plan.id,
                'name': plan.name,
                'price': plan.price,
                'currency': plan.currency,
                'interval': plan.billing_cycle,
                'features': plan.features
            }
            for plan in plans
        ]
