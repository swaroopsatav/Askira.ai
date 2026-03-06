import logging
from django.contrib.auth import authenticate
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.conf import settings
from rest_framework import generics, permissions, status
from rest_framework.decorators import renderer_classes, api_view
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from ..models import User
from ..serializers import UserRegisterSerializer, CustomTokenObtainPairSerializer
from ..utils import api_response, send_custom_email
from ..mixins import APIResponseMixin
from ..throttles import AuthRateThrottle, IPBasedRateThrottle, LoginAttemptThrottle, FailedLoginThrottle
from subscriptions.models import Subscription

# Set up logging
logger = logging.getLogger(__name__)


@renderer_classes([JSONRenderer])
class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [permissions.AllowAny]
    throttle_classes = [AuthRateThrottle, LoginAttemptThrottle, FailedLoginThrottle]

    def post(self, request, *args, **kwargs):
        identifier = request.data.get('username')
        password = request.data.get('password')
        mfa_code = request.data.get('mfa_code')

        if not identifier or not password:
            logger.warning("Missing username/email or password in request")
            return Response({'detail': 'Username/email and password are required.'}, status=400)

        logger.info(f"Login attempt for user identifier: {identifier}")

        try:
            # First, check if the user exists and has valid credentials
            from django.contrib.auth import get_user_model
            User = get_user_model()

            try:
                # Try to find the user by username or email
                user_obj = User.objects.filter(username=identifier).first()
                if not user_obj and '@' in identifier:
                    user_obj = User.objects.filter(email=identifier).first()

                # If user exists, check if they're banned
                if user_obj:
                    from forum.models import UserBan
                    from django.utils import timezone

                    # Check for active permanent bans
                    permanent_ban = UserBan.objects.filter(
                        user=user_obj,
                        is_active=True,
                        end_date__isnull=True
                    ).first()

                    # Check for active temporary bans
                    temp_ban = UserBan.objects.filter(
                        user=user_obj,
                        is_active=True,
                        end_date__gt=timezone.now()
                    ).first()

                    if permanent_ban:
                        logger.warning(f"Banned user attempted to log in: {identifier}")
                        return Response({
                            'detail': 'Your account has been permanently banned. Please contact support for more information.'
                        }, status=403)

                    if temp_ban:
                        logger.warning(f"Temporarily banned user attempted to log in: {identifier}")
                        return Response({
                            'detail': f'Your account is temporarily banned until {temp_ban.end_date.strftime("%Y-%m-%d %H:%M:%S")}. Please contact support for more information.'
                        }, status=403)
            except Exception as e:
                logger.error(f"Error checking ban status: {str(e)}")

            # Proceed with normal authentication
            user = authenticate(request, username=identifier, password=password)
            if not user:
                logger.warning("Invalid login credentials")
                # Increment failed login attempts counter
                for throttle in self.get_throttles():
                    if isinstance(throttle, LoginAttemptThrottle):
                        throttle.increment_failed_attempts(request, self)
                    # Apply the FailedLoginThrottle specifically for failed login attempts
                    if isinstance(throttle, FailedLoginThrottle):
                        # This will count against the failed_login rate limit
                        throttle.allow_request(request, self)
                return Response({'detail': 'Invalid credentials'}, status=401)

            # 🔒 Check if user is verified
            if not getattr(user, 'is_verified', False):
                logger.warning(f"Unverified user attempted to log in: {user.username}")
                return Response({'detail': 'Account not verified. Please verify your email.'}, status=403)

            # 🔒 Check if password has expired
            if user.is_password_expired():
                logger.warning(f"User with expired password attempted to log in: {user.username}")
                return Response({
                    'detail': 'Your password has expired and must be changed.',
                    'password_expired': True,
                    'user_id': user.id,
                    'days_remaining': 0
                }, status=403)

            # 🔒 Check if password is about to expire (within 7 days)
            days_remaining = user.password_days_remaining()
            if 0 < days_remaining <= 7:
                logger.info(f"User with password expiring soon logged in: {user.username}, {days_remaining} days remaining")
                # We'll still allow login but include a warning in the response

            # 🔒 Check if MFA is enabled for this user
            if user.mfa_enabled:
                # If MFA is enabled, check if MFA code is provided
                if not mfa_code:
                    # If no MFA code is provided, return a response indicating MFA is required
                    logger.info(f"MFA required for user: {user.username}")
                    return Response({
                        'detail': 'MFA verification required',
                        'mfa_required': True,
                        'user_id': user.id,
                        'mfa_method': user.mfa_method
                    }, status=200)

                # If MFA code is provided, verify it
                from ..mfa import verify_totp_code, verify_backup_code, verify_email_code

                # Verify the code based on the MFA method
                verified = False
                if user.mfa_method == 'totp':
                    verified = verify_totp_code(user.mfa_secret, mfa_code)
                elif user.mfa_method == 'email':
                    verified = verify_email_code(user, mfa_code)

                # If not verified by primary method, try backup code
                if not verified:
                    verified = verify_backup_code(user, mfa_code)

                if not verified:
                    logger.warning(f"Invalid MFA code for user: {user.username}")
                    return Response({'detail': 'Invalid MFA code'}, status=401)

                # Update last used timestamp
                from django.utils import timezone
                user.mfa_last_used = timezone.now()
                user.save(update_fields=['mfa_last_used'])

                logger.info(f"MFA verification successful for user: {user.username}")

            # If verified and MFA check passed, continue with login and token generation 
            response = super().post(request, *args, **kwargs)

            if response.status_code == 200:
                # Get user's active subscription if any
                subscription = None
                try:
                    subscription = Subscription.objects.filter(
                        user=user, 
                        status='active'
                    ).order_by('-created_at').first()
                except Exception as e:
                    logger.error(f"Error fetching subscription for user {user.username}: {str(e)}")

                # Prepare subscription data for response
                subscription_data = None
                if subscription:
                    subscription_data = {
                        'id': subscription.id,
                        'plan_name': subscription.plan.name,
                        'status': subscription.status,
                        'is_active': subscription.is_active,
                        'chat_messages_used': subscription.chat_messages_used,
                        'chat_messages_limit': subscription.plan.chat_messages_limit,
                        'has_reached_chat_limit': subscription.has_reached_chat_limit(),
                        'current_period_end': subscription.current_period_end.isoformat() if subscription.current_period_end else None,
                    }

                # Calculate password expiration data
                days_remaining = user.password_days_remaining()
                password_expiring_soon = 0 < days_remaining <= 7

                response.data['user'] = {
                    'id': str(user.id),
                    'username': user.username,
                    'email': user.email,
                    'is_verified': user.is_verified,
                    'is_active': user.is_active,
                    'isAuthenticated': True,
                    'mfa_enabled': user.mfa_enabled,
                    'role': user.role,
                    'is_admin': user.is_admin(),
                    'subscription': subscription_data,
                    'password_expiring_soon': password_expiring_soon,
                    'password_days_remaining': days_remaining if password_expiring_soon else None,
                }

                response.data['role'] = "user"

                logger.info(f"User {user.username} logged in successfully.")

                # Reset failed login attempts counter
                for throttle in self.get_throttles():
                    if isinstance(throttle, LoginAttemptThrottle):
                        throttle.reset_failed_attempts(request, self)

            return response

        except Exception as e:
            logger.exception(f"Error during login: {str(e)}")
            return Response({'detail': 'An unexpected error occurred. Please try again later.'}, status=500)


class RegisterView(APIResponseMixin, generics.CreateAPIView):
    queryset = User.objects.all().only('username', 'email', 'is_active', 'is_verified', 'password')
    serializer_class = UserRegisterSerializer
    permission_classes = [permissions.AllowAny]
    throttle_classes = [AuthRateThrottle, IPBasedRateThrottle]

    def perform_create(self, serializer):
        try:
            user = serializer.save()
            logger.info(f"New user registered: {user.username} (ID: {user.id})")

            # Send email verification
            if user.email:
                uid = urlsafe_base64_encode(force_bytes(user.pk))
                token = default_token_generator.make_token(user)
                verification_link = f"{settings.FRONTEND_URL}/verify-email/{uid}/{token}/"
                try:
                    send_custom_email(
                        subject="Verify Your Email Address",
                        message=f"Hi {user.username},\n\nPlease click the link below to verify your email address:\n{verification_link}\n\nIf you didn't register for an account, please ignore this email.",
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[user.email],
                        fail_silently=False
                    )
                    logger.info(f"Verification email sent to: {user.email} for user: {user.username} (ID: {user.id})")
                except Exception as e:
                    logger.error(f"Failed to send verification email: {str(e)}")
                    raise
            return user

        except Exception as e:
            logger.error(f"Error during user registration: {str(e)}")
            raise


class LogoutView(APIView):
    """
    Handles user logout by blacklisting the refresh token.
    """
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [AuthRateThrottle]

    def post(self, request, *args, **kwargs):
        try:
            refresh_token = request.data.get('refresh')
            if not refresh_token:
                return api_response(
                    message='Refresh token is required.',
                    status_code=status.HTTP_400_BAD_REQUEST,
                    success=False,
                    request=request
                )

            token = RefreshToken(refresh_token)
            token.blacklist()
            logger.info(f"User logged out: {request.user.username} (ID: {request.user.id})")
            return api_response(
                message='Logout successful.',
                status_code=status.HTTP_200_OK,
                request=request
            )

        except Exception as e:
            logger.error(f"Error during logout: {str(e)}")
            return api_response(
                message='Invalid or expired token.',
                status_code=status.HTTP_400_BAD_REQUEST,
                success=False,
                request=request
            )
