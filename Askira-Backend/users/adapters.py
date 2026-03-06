from allauth.account.adapter import DefaultAccountAdapter
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.conf import settings
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
import logging

logger = logging.getLogger(__name__)


class CustomAccountAdapter(DefaultAccountAdapter):
    """
    Custom adapter for django-allauth to customize account behavior.
    """

    def save_user(self, request, user, form, commit=True):
        """
        Saves a new user instance and sends a verification email.
        """
        user = super().save_user(request, user, form, commit=False)
        user.is_verified = False  # Ensure new users are not verified by default

        if commit:
            user.save()

            # Send verification email
            self.send_verification_email(request, user)

        return user

    def send_verification_email(self, request, user):
        """
        Sends a verification email to the user.
        """
        if user.email:
            try:
                uid = urlsafe_base64_encode(force_bytes(user.pk))
                token = default_token_generator.make_token(user)

                # Build the verification URL
                current_site = request.get_host()
                protocol = 'https' if request.is_secure() else 'http'
                verification_link = f"{protocol}://{current_site}/verify-email/{uid}/{token}"

                # Send the email
                send_mail(
                    subject="Verify Your Email Address",
                    message=f"Hi {user.username},\n\nPlease click the link below to verify your email address:\n{verification_link}\n\nIf you didn't register for an account, please ignore this email.",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False
                )

                logger.info(f"Verification email sent to: {user.email} for user: {user.username} (ID: {user.id})")
            except Exception as e:
                logger.error(f"Error sending verification email to {user.email}: {str(e)}")
                raise


class CustomSocialAccountAdapter(DefaultSocialAccountAdapter):
    """
    Custom adapter for django-allauth to customize social account behavior.
    """

    def pre_social_login(self, request, sociallogin):
        """
        Invoked just after a user successfully authenticates via a social provider,
        but before the login is actually processed.
        """
        # If the user is already authenticated and is connecting a social account
        if request.user.is_authenticated:
            return

        # If the social account has no email, we can't do anything
        if not sociallogin.email_addresses:
            return

        # If the social account has an email, check if it matches an existing user
        email = sociallogin.email_addresses[0].email
        user = sociallogin.user

        # Set the user as verified since they've authenticated through a social provider
        user.is_verified = True

        # If the user is new, log it
        if not sociallogin.is_existing:
            logger.info(f"New social login for email: {email}")

    def save_user(self, request, sociallogin, form=None):
        """
        Saves a newly signed up social login. In case of auto-signup,
        the signup form is not available.
        """
        user = super().save_user(request, sociallogin, form)

        # Set the user as verified since they've authenticated through a social provider
        user.is_verified = True

        # Set the user role to STUDENT for social authentication
        user.role = user.STUDENT

        user.save()

        logger.info(f"Social user saved: {user.username} (ID: {user.id}) with role: {user.role}")

        return user
