"""
Email utilities for the Askira project.

This module provides utilities for sending emails in both synchronous and asynchronous contexts.
"""
import logging
from django.core.mail import EmailMessage, get_connection
from django.conf import settings
from asgiref.sync import sync_to_async

# Set up logging
logger = logging.getLogger(__name__)

def send_email(subject, message, from_email, recipient_list, fail_silently=False, html_message=None):
    """
    Send an email using Django's email system.
    
    Args:
        subject (str): Email subject
        message (str): Email body (plain text)
        from_email (str): Sender email address (or None to use DEFAULT_FROM_EMAIL)
        recipient_list (list): List of recipient email addresses
        fail_silently (bool): Whether to suppress exceptions
        html_message (str): Optional HTML version of the message
        
    Returns:
        tuple: (success, error_message)
    """
    try:
        connection = get_connection(
            host=settings.EMAIL_HOST,
            port=settings.EMAIL_PORT,
            username=settings.EMAIL_HOST_USER,
            password=settings.EMAIL_HOST_PASSWORD,
            use_tls=settings.EMAIL_USE_TLS
        )
        connection.open()
        
        email = EmailMessage(
            subject=subject,
            body=message,
            from_email=from_email or settings.DEFAULT_FROM_EMAIL,
            to=recipient_list,
            connection=connection,
        )
        
        if html_message:
            email.content_subtype = "html"
            email.body = html_message
            
        email.send(fail_silently=fail_silently)
        connection.close()
        
        logger.info(f"Email sent to {', '.join(recipient_list)}: {subject}")
        return True, None
    except Exception as e:
        error_msg = f"Failed to send email: {str(e)}"
        logger.error(error_msg)
        if not fail_silently:
            raise
        return False, error_msg

# Asynchronous version of the email sending function for use in async contexts
send_email_async = sync_to_async(send_email)