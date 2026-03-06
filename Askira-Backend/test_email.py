import os
import django
import sys

# Add the project directory to the Python path
sys.path.append('/home/aspl-81/PycharmProjects/Askira')

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Askira.Askira.settings.dev')
django.setup()

from django.core.mail import send_mail
from django.conf import settings
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_email():
    """
    Test sending an email using Django's send_mail function.
    """
    try:
        # Print email settings for debugging
        logger.info(f"Email settings:")
        logger.info(f"EMAIL_HOST: {settings.EMAIL_HOST}")
        logger.info(f"EMAIL_PORT: {settings.EMAIL_PORT}")
        logger.info(f"EMAIL_HOST_USER: {settings.EMAIL_HOST_USER}")
        logger.info(f"EMAIL_USE_TLS: {settings.EMAIL_USE_TLS}")
        logger.info(f"DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")

        # Send a test email
        subject = "Test Email from Askira"
        message = "This is a test email to verify that the email functionality is working correctly."
        from_email = settings.DEFAULT_FROM_EMAIL
        recipient_list = [settings.DEFAULT_FROM_EMAIL]  # Send to yourself for testing

        logger.info(f"Sending test email to {recipient_list}")

        result = send_mail(
            subject=subject,
            message=message,
            from_email=from_email,
            recipient_list=recipient_list,
            fail_silently=False
        )

        if result == 1:
            logger.info("Test email sent successfully!")
            return True
        else:
            logger.error(f"Failed to send test email. Result: {result}")
            return False

    except Exception as e:
        logger.error(f"Error sending test email: {str(e)}")
        return False

if __name__ == "__main__":
    test_email()
