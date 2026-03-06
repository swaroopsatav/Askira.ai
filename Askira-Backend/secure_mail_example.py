import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def send_email(subject, message, recipient_list, from_email=None, html_message=None):
    """
    Send an email using the configured email settings.
    
    Args:
        subject (str): The subject of the email
        message (str): The plain text message
        recipient_list (list): List of recipient email addresses
        from_email (str, optional): Sender email address. Defaults to EMAIL_HOST_USER.
        html_message (str, optional): HTML version of the message. Defaults to None.
        
    Returns:
        bool: True if the email was sent successfully, False otherwise
    """
    try:
        # Get email settings from environment variables
        email_host = os.environ.get('EMAIL_HOST', 'smtp.gmail.com')
        email_port = int(os.environ.get('EMAIL_PORT', 587))
        email_host_user = os.environ.get('EMAIL_HOST_USER')
        email_host_password = os.environ.get('EMAIL_HOST_PASSWORD')
        use_tls = os.environ.get('EMAIL_USE_TLS', 'True').lower() == 'true'
        
        # Use the provided from_email or default to EMAIL_HOST_USER
        from_email = from_email or email_host_user
        
        # Check if credentials are provided
        if not email_host_user or not email_host_password:
            logger.error("Email credentials are not set in environment variables.")
            return False
        
        # Create message
        msg = MIMEMultipart('alternative')
        msg['From'] = from_email
        msg['Subject'] = subject
        
        # Attach plain text message
        msg.attach(MIMEText(message, 'plain'))
        
        # Attach HTML message if provided
        if html_message:
            msg.attach(MIMEText(html_message, 'html'))
        
        # Connect to SMTP server
        server = smtplib.SMTP(email_host, email_port)
        
        if use_tls:
            server.starttls()
        
        server.login(email_host_user, email_host_password)
        
        # Send email to each recipient
        for recipient in recipient_list:
            msg['To'] = recipient
            server.send_message(msg)
            logger.info(f"Email sent to {recipient}")
        
        server.quit()
        logger.info(f"Email with subject '{subject}' sent successfully to {len(recipient_list)} recipients.")
        return True
            
    except Exception as e:
        logger.error(f"Error sending email: {str(e)}")
        return False

if __name__ == "__main__":
    # Example usage
    subject = "Test Email from Askira"
    message = "This is a test email to verify that the email functionality is working correctly."
    recipient_list = [os.environ.get('EMAIL_HOST_USER')]  # Send to yourself for testing
    
    send_email(subject, message, recipient_list)