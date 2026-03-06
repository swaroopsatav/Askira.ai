import logging
import os
from django.contrib.auth.tokens import default_token_generator
from django.shortcuts import get_object_or_404
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from ..models import User
from ..serializers import PasswordResetRequestSerializer, PasswordResetConfirmSerializer
from ..utils import api_response, cached
from ..throttles import SensitiveOperationRateThrottle, IPBasedRateThrottle

# Set up logging
logger = logging.getLogger(__name__)


class PasswordResetConfirmView(APIView):
    """
    Handles the confirmation of a password reset request.

    This view expects a uidb64 (base64 encoded user ID), token, and new password.
    It validates the token, then resets the user's password if valid.
    """
    serializer_class = PasswordResetConfirmSerializer
    throttle_classes = [SensitiveOperationRateThrottle, IPBasedRateThrottle]

    def post(self, request, uidb64, token, *args, **kwargs):
        try:
            # Validate the request data using the serializer
            serializer = self.serializer_class(data=request.data)
            if not serializer.is_valid():
                return api_response(
                    message='Invalid data provided.',
                    errors=serializer.errors,
                    status_code=status.HTTP_400_BAD_REQUEST,
                    success=False,
                    request=request
                )
            
            # Get the validated password
            password = serializer.validated_data['password']

            try:
                # Decode the user ID from base64
                uid = force_str(urlsafe_base64_decode(uidb64))
                user = User.objects.get(pk=uid)

                # Check if the token is valid
                if default_token_generator.check_token(user, token):
                    # Check if the new password hash would be in the password history
                    # We need to temporarily set the password to check its hash
                    old_password = user.password
                    user.set_password(password)
                    new_password_hash = user.password

                    # Restore the old password hash
                    user.password = old_password

                    # Check if the new password is in the history
                    if user.is_password_in_history(new_password_hash):
                        logger.warning(f"Password reset attempt with password in history for user: {user.username} (ID: {user.id})")
                        return api_response(
                            message='You cannot reuse a previous password. Please choose a different password.',
                            status_code=status.HTTP_400_BAD_REQUEST,
                            success=False,
                            request=request
                        )

                    # Set the new password
                    user.set_password(password)
                    # Update password_changed_at timestamp
                    from django.utils import timezone
                    user.password_changed_at = timezone.now()
                    user.save(update_fields=['password', 'password_changed_at', 'password_history'])  # Update password-related fields

                    # Log the successful password reset
                    logger.info(f"Password reset successful for user: {user.username} (ID: {user.id})")

                    # Return success response
                    return api_response(
                        message='Password has been reset successfully.',
                        success=True,
                        status_code=status.HTTP_200_OK,
                        request=request
                    )
                else:
                    # Log the invalid token attempt
                    logger.warning(f"Invalid token used for password reset for user ID: {uid}")

                    # Return error response
                    return api_response(
                        message='Invalid or expired token. Please request a new password reset link.',
                        status_code=status.HTTP_400_BAD_REQUEST,
                        success=False,
                        request=request
                    )

            except (TypeError, ValueError, OverflowError, User.DoesNotExist) as e:
                # Log the error with specific error type
                logger.warning(f"Invalid password reset attempt with error: {type(e).__name__}: {str(e)}")

                # Return generic error to prevent user enumeration
                return api_response(
                    message='Invalid reset link. Please request a new password reset.',
                    status_code=status.HTTP_400_BAD_REQUEST,
                    success=False,
                    request=request
                )
            except Exception as e:
                # Log unexpected errors
                logger.error(f"Unexpected error during password reset: {type(e).__name__}: {str(e)}")

                # Return generic error message
                return api_response(
                    message='An error occurred during password reset. Please try again later.',
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    success=False,
                    request=request
                )

        except Exception as e:
            logger.error(f"Unexpected error in password reset view: {type(e).__name__}: {str(e)}")
            return api_response(
                message='An error occurred. Please try again later.',
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                success=False,
                request=request
            )


class PasswordResetRequestView(APIView):
    """
    Handles the request for a password reset email.
    """
    serializer_class = PasswordResetRequestSerializer
    throttle_classes = [SensitiveOperationRateThrottle, IPBasedRateThrottle]

    def post(self, request, *args, **kwargs):
        try:
            logger.info(f"Password reset request received. Data: {request.data}")
            
            email = request.data.get('email')
            if not email:
                logger.warning("No email provided in password reset request")
                return api_response(
                    message='Email is required.',
                    status_code=status.HTTP_400_BAD_REQUEST,
                    success=False,
                    request=request
                )

            logger.info(f"Looking up user with email: {email}")
            user = get_user_by_email(email, request=request)

            if user:
                logger.info(f"User found: {user.username} (ID: {user.id})")
                try:
                    # Generate a secure token
                    uid = urlsafe_base64_encode(force_bytes(user.pk))
                    token = default_token_generator.make_token(user)
                    logger.debug(f"Generated UID: {uid}, Token: {token}")

                    # Get frontend URL from environment variable with fallback (using HTTPS)
                    frontend_url = os.environ.get('FRONTEND_URL', 'https://localhost:5173')
                    logger.debug(f"Using frontend URL: {frontend_url}")

                    # Create reset link with encoded user ID instead of email
                    reset_link = f"{frontend_url}/password-reset/{uid}/{token}/"
                    logger.debug(f"Reset link: {reset_link}")

                    # Prepare email content
                    subject = "Password Reset Request"
                    logger.debug("Preparing email content...")

                    # Try to use HTML template if available
                    try:
                        logger.debug("Attempting to render HTML email template...")
                        html_message = render_to_string('email/password_reset.html', {
                            'user': user,
                            'reset_link': reset_link,
                            'site_name': os.environ.get('SITE_NAME', 'Askira')
                        })
                        logger.debug("Successfully rendered HTML email template")
                    except Exception as e:
                        logger.warning(f"Failed to render HTML email template: {str(e)}")
                        html_message = None

                    # Plain text fallback
                    plain_message = f"""
                    Hello {user.username},

                    You requested a password reset. Please click the link below to reset your password:

                    {reset_link}

                    If you didn't request this, please ignore this email.

                    This link will expire in 24 hours for security reasons.
                    """.strip()

                    logger.debug("Sending email...")
                    logger.debug(f"From: {settings.DEFAULT_FROM_EMAIL}")
                    logger.debug(f"To: {email}")
                    logger.debug(f"Subject: {subject}")
                    
                    # Enable debug logging for email
                    import smtplib
                    smtplib.debuglevel = 1
                    
                    # Try to send email
                    try:
                        send_mail(
                            subject=subject,
                            message=plain_message,
                            from_email=settings.DEFAULT_FROM_EMAIL,
                            recipient_list=[email],
                            html_message=html_message,
                            fail_silently=False
                        )
                        logger.info(f"Password reset email sent to: {email} for user: {user.username} (ID: {user.id})")
                    except Exception as e:
                        logger.error(f"Failed to send email: {str(e)}")
                        logger.error(f"Email settings: HOST={getattr(settings, 'EMAIL_HOST', 'Not set')}, PORT={getattr(settings, 'EMAIL_PORT', 'Not set')}, USE_TLS={getattr(settings, 'EMAIL_USE_TLS', 'Not set')}")
                        raise

                except Exception as e:
                    logger.error(f"Error in password reset process: {str(e)}", exc_info=True)
                    # Continue to return success to prevent user enumeration

            # Always return the same response regardless of whether the email exists
            # This prevents user enumeration
            logger.info("Returning success response to prevent user enumeration")
            return api_response(
                message='If your email is registered, you will receive password reset instructions.',
                status_code=status.HTTP_200_OK,
                success=True,
                request=request
            )

        except Exception as e:
            logger.error("Unexpected error in password reset request", exc_info=True)
            logger.error(f"Request data: {request.data}")
            logger.error(f"Error details: {str(e)}")
            return api_response(
                message='An error occurred. Please try again later.',
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                success=False,
                request=request
            )


@cached(timeout=3600, key_prefix='user_by_email')
def get_user_by_email(email, request=None):
    """
    Get a user by email with caching.

    This function is cached for 1 hour to reduce database load for frequent
    password reset requests for the same email.

    Args:
        email (str): The email to look up
        request (HttpRequest, optional): The request object. Defaults to None.

    Returns:
        User or None: The user object if found, None otherwise
    """
    try:
        # Only select the fields we need for password reset
        return User.objects.only('id', 'username', 'email').get(email=email)
    except User.DoesNotExist:
        return None


class PasswordResetVerifyView(APIView):
    """
    Verifies if a password reset token is valid.
    """
    permission_classes = [AllowAny]
    throttle_classes = [SensitiveOperationRateThrottle, IPBasedRateThrottle]

    def get(self, request, uidb64, token):
        """
        Verify if the password reset token is valid.
        """
        try:
            # Decode the user ID from base64
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)

            # Check if the token is valid
            if default_token_generator.check_token(user, token):
                return api_response(
                    message='Token is valid.',
                    data={'valid': True},
                    status_code=status.HTTP_200_OK,
                    request=request
                )
            else:
                return api_response(
                    message='Invalid or expired token.',
                    data={'valid': False},
                    status_code=status.HTTP_400_BAD_REQUEST,
                    success=False,
                    request=request
                )

        except (TypeError, ValueError, OverflowError, User.DoesNotExist) as e:
            # Log the error with specific error type
            logger.warning(f"Invalid password reset verification attempt: {type(e).__name__}: {str(e)}")
            return api_response(
                message='Invalid reset link.',
                data={'valid': False},
                status_code=status.HTTP_400_BAD_REQUEST,
                success=False,
                request=request
            )
        except Exception as e:
            # Log unexpected errors
            logger.error(f"Unexpected error during password reset verification: {type(e).__name__}: {str(e)}")
            return api_response(
                message='An error occurred during verification.',
                data={'valid': False},
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                success=False,
                request=request
            )
