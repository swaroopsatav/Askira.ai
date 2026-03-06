import logging
from django.contrib.auth.tokens import default_token_generator
from django.shortcuts import get_object_or_404
from django.utils.encoding import force_str, force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.conf import settings
from django.core.mail import send_mail
from rest_framework import permissions, status
from rest_framework.views import APIView
from ..models import User
from ..utils import api_response
from ..throttles import SensitiveOperationRateThrottle, IPBasedRateThrottle

# Set up logging
logger = logging.getLogger(__name__)


class EmailVerificationView(APIView):
    """
    Handles the verification of user email addresses.
    """
    permission_classes = [permissions.AllowAny]
    throttle_classes = [SensitiveOperationRateThrottle, IPBasedRateThrottle]

    def get(self, request, uidb64, token, *args, **kwargs):
        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)

            if not user.is_active:
                logger.warning(f"Inactive user attempted email verification: {user.username} (ID: {user.id})")
                return api_response(
                    message='Account is inactive.',
                    status_code=status.HTTP_400_BAD_REQUEST,
                    success=False,
                    request=request
                )

            if default_token_generator.check_token(user, token):
                user.is_verified = True
                user.save(update_fields=['is_verified'])
                logger.info(f"Email verified for user: {user.username} (ID: {user.id})")
                return api_response(
                    message='Email verification successful. You can now log in.',
                    status_code=status.HTTP_200_OK,
                    request=request
                )
            else:
                logger.warning(f"Invalid token used for email verification: UID: {uidb64}")
                return api_response(
                    message='Invalid verification link.',
                    status_code=status.HTTP_400_BAD_REQUEST,
                    success=False,
                    request=request
                )
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            logger.error(f"Invalid email verification request with uidb64: {uidb64}")
            return api_response(
                message='Invalid verification link.',
                status_code=status.HTTP_400_BAD_REQUEST,
                success=False,
                request=request
            )


class ResendVerificationEmailView(APIView):
    """
    Handles resending verification emails to users who haven't verified their email yet.
    """
    throttle_classes = [SensitiveOperationRateThrottle, IPBasedRateThrottle]

    def post(self, request, *args, **kwargs):
        try:
            email = request.data.get('email')

            if not email:
                return api_response(
                    message='Email is required.',
                    status_code=status.HTTP_400_BAD_REQUEST,
                    success=False,
                    request=request
                )

            user = get_object_or_404(User, email=email)

            if not user.is_active:
                return api_response(
                    message='Account is inactive.',
                    status_code=status.HTTP_400_BAD_REQUEST,
                    success=False,
                    request=request
                )

            if user.is_verified:
                return api_response(
                    message='This email is already verified.',
                    status_code=status.HTTP_400_BAD_REQUEST,
                    success=False,
                    request=request
                )

            # Generate verification token
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            verification_link = f"{settings.FRONTEND_URL}/verify-email/{uid}/{token}/"

            try:
                # Send verification email
                send_mail(
                    subject="Verify Your Email Address",
                    message=f"Hi {user.username},\n\nPlease click the link below to verify your email address:\n{verification_link}\n\nIf you didn't register for an account, please ignore this email.",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False
                )

                logger.info(f"Verification email resent to: {user.email} for user: {user.username} (ID: {user.id})")

                return api_response(
                    message='Verification email has been resent.',
                    status_code=status.HTTP_200_OK,
                    request=request
                )

            except Exception as e:
                logger.error(f"Failed to send verification email to {user.email}: {str(e)}")
                return api_response(
                    message='Failed to send verification email. Please try again later.',
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    success=False,
                    request=request
                )

        except User.DoesNotExist:
            return api_response(
                message='User with this email does not exist.',
                status_code=status.HTTP_404_NOT_FOUND,
                success=False,
                request=request
            )
        except Exception as e:
            logger.error(f"Error in ResendVerificationEmailView: {str(e)}")
            return api_response(
                message='An error occurred. Please try again later.',
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                success=False,
                request=request
            )
