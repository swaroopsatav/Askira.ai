from django.core.management.base import BaseCommand
from django.core.mail import get_connection, EmailMessage
from django.conf import settings
import logging


class Command(BaseCommand):
    help = 'Send a test email using Django email settings.'

    def add_arguments(self, parser):
        parser.add_argument('--to', type=str, help='Recipient email address')
        parser.add_argument('--subject', type=str, help='Email subject')
        parser.add_argument('--body', type=str, help='Email body text')

    def handle(self, *args, **kwargs):
        logger = logging.getLogger(__name__)
        connection = None

        try:
            to_email = kwargs.get('to', 'swaroopsatav3011@gmail.com')
            subject = kwargs.get('subject', 'Hello')
            body = kwargs.get('body', 'This is a test message from Python.')

            if not to_email or not '@' in to_email:
                raise ValueError('Invalid recipient email address')

            connection = get_connection(
                host='smtp.gmail.com',
                port=587,
                username='swaroopsatav2468@gmail.com',
                password='uachmevzmvygpote',
                use_tls=True
            )
            connection.open()

            email = EmailMessage(
                subject=subject,
                body=body,
                from_email='swaroopsatav2468@gmail.com',
                to=[to_email],
                connection=connection,
            )
            email.send()

            self.stdout.write(self.style.SUCCESS('✅ Test email sent successfully!'))

        except ValueError as e:
            logger.error(f"Validation error: {str(e)}")
            self.stderr.write(self.style.ERROR(f'❌ {str(e)}'))

        except Exception as e:
            logger.error(f"Email sending failed: {str(e)}")
            self.stderr.write(self.style.ERROR(f'❌ Failed to send test email: {e}'))

        finally:
            if connection:
                connection.close()
