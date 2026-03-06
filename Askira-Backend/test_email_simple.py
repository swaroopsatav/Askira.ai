import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_email():
    """
    Test sending an email using Python's smtplib.
    """
    try:
        # Use hardcoded settings for testing (from mail.py)
        # In production, these should come from environment variables
        email_host = 'smtp.gmail.com'
        email_port = 587
        email_host_user = 'swaroopsatav2468@gmail.com'
        email_host_password = 'uachmevzmvygpote'  # App password, not actual Gmail password
        use_tls = True

        # Log email settings (except password)
        logger.info(f"Email settings:")
        logger.info(f"EMAIL_HOST: {email_host}")
        logger.info(f"EMAIL_PORT: {email_port}")
        logger.info(f"EMAIL_HOST_USER: {email_host_user}")
        logger.info(f"EMAIL_USE_TLS: {use_tls}")

        # Check if credentials are provided
        if not email_host_user or not email_host_password:
            logger.error("Email credentials are not set in environment variables.")
            return False

        # Create message
        msg = MIMEMultipart()
        msg['From'] = email_host_user
        msg['To'] = email_host_user  # Send to yourself for testing
        msg['Subject'] = "Test Email from Askira"

        body = "This is a test email to verify that the email functionality is working correctly."
        msg.attach(MIMEText(body, 'plain'))

        logger.info(f"Connecting to SMTP server: {email_host}:{email_port}")

        # Connect to SMTP server
        server = smtplib.SMTP(email_host, email_port)
        server.set_debuglevel(1)  # Show SMTP conversation for debugging

        if use_tls:
            logger.info("Starting TLS")
            server.starttls()

        logger.info(f"Logging in as {email_host_user}")
        server.login(email_host_user, email_host_password)

        logger.info(f"Sending email to {email_host_user}")
        server.send_message(msg)
        server.quit()

        logger.info("Test email sent successfully!")
        return True

    except Exception as e:
        logger.error(f"Error sending test email: {str(e)}")
        return False

if __name__ == "__main__":
    test_email()
