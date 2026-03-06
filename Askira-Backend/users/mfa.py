"""
Multi-Factor Authentication utilities for the Askira project.

This module provides utilities for generating, verifying, and managing
TOTP (Time-based One-Time Password) codes and backup codes for MFA.
"""

import base64
import os
import time
import logging
import random
import pyotp
import qrcode
import io
from datetime import datetime, timedelta
from django.conf import settings
from django.core.mail import send_mail
from django.core.cache import cache
from django.template.loader import render_to_string
from django.utils import timezone

# Set up logging
logger = logging.getLogger(__name__)

# Constants
MFA_TOTP_DIGITS = 6
MFA_TOTP_INTERVAL = 30  # seconds
MFA_BACKUP_CODES_COUNT = 10
MFA_BACKUP_CODE_LENGTH = 8
MFA_EMAIL_CODE_EXPIRY = 10  # minutes


def generate_totp_secret():
    """
    Generate a new TOTP secret key.

    Returns:
        str: A base32-encoded secret key for TOTP.
    """
    return pyotp.random_base32()


def get_totp_for_secret(secret):
    """
    Get a TOTP object for the given secret.

    Args:
        secret (str): The TOTP secret key.

    Returns:
        pyotp.TOTP: A TOTP object for generating and verifying codes.
    """
    return pyotp.TOTP(secret, digits=MFA_TOTP_DIGITS, interval=MFA_TOTP_INTERVAL)


def verify_totp_code(secret, code):
    """
    Verify a TOTP code against the given secret.

    Args:
        secret (str): The TOTP secret key.
        code (str): The TOTP code to verify.

    Returns:
        bool: True if the code is valid, False otherwise.
    """
    if not secret or not code:
        return False

    totp = get_totp_for_secret(secret)
    try:
        return totp.verify(code)
    except Exception:
        return False


def generate_totp_uri(secret, username, issuer="Askira"):
    """
    Generate a TOTP URI for QR code generation.

    Args:
        secret (str): The TOTP secret key.
        username (str): The username to associate with the TOTP.
        issuer (str): The issuer name to display in authenticator apps.

    Returns:
        str: A TOTP URI for QR code generation.
    """
    if not secret or not username:
        raise ValueError("Secret and username are required")
    totp = get_totp_for_secret(secret)
    return totp.provisioning_uri(username, issuer_name=issuer)


def generate_qr_code_image(uri):
    """
    Generate a QR code image for the given URI.

    Args:
        uri (str): The URI to encode in the QR code.

    Returns:
        bytes: The QR code image data as PNG.
    """
    if not uri:
        raise ValueError("URI is required")

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(uri)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    # Convert the image to bytes
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)

    return img_bytes.getvalue()


def generate_backup_codes():
    """
    Generate a set of backup codes for MFA recovery.

    Returns:
        list: A list of backup codes.
    """
    codes = []
    for _ in range(MFA_BACKUP_CODES_COUNT):
        try:
            # Generate a random code
            code = base64.b32encode(os.urandom(5)).decode('utf-8')
            # Take only the first MFA_BACKUP_CODE_LENGTH characters and convert to uppercase
            code = code[:MFA_BACKUP_CODE_LENGTH].upper()
            # Insert a hyphen in the middle for readability
            code = f"{code[:4]}-{code[4:]}"
            codes.append(code)
        except Exception as e:
            logger.error(f"Error generating backup code: {str(e)}")
            raise

    return codes


def verify_backup_code(user, code):
    """
    Verify a backup code for the given user.

    Args:
        user: The user object.
        code (str): The backup code to verify.

    Returns:
        bool: True if the code is valid, False otherwise.
    """
    if not user or not user.mfa_backup_codes or not code:
        return False

    try:
        # Normalize the code (remove hyphens, convert to uppercase)
        normalized_code = code.replace('-', '').upper()

        # Check if the code exists in the user's backup codes
        for backup_code in user.mfa_backup_codes:
            if backup_code.replace('-', '') == normalized_code:
                # Remove the used backup code
                user.mfa_backup_codes.remove(backup_code)
                user.save(update_fields=['mfa_backup_codes'])

                # Log the use of a backup code
                logger.info(f"Backup code used for user {user.username}")

                return True

        return False
    except Exception as e:
        logger.error(f"Error verifying backup code: {str(e)}")
        return False


def send_email_verification_code(user):
    """
    Send an email with a verification code for email-based MFA.

    Args:
        user: The user object.

    Returns:
        str: The verification code that was sent.
    """
    if not user or not user.email:
        raise ValueError("Valid user with email is required")

    try:
        # Generate a 6-digit code
        code = ''.join([str(random.randint(0, 9)) for _ in range(6)])

        # Store the code and its expiry time in cache
        cache_key = f"mfa_email_code_{user.id}"
        expiry_time = timezone.now() + timedelta(minutes=MFA_EMAIL_CODE_EXPIRY)
        cache.set(cache_key, {
            'code': code,
            'expiry': expiry_time.timestamp()
        }, timeout=MFA_EMAIL_CODE_EXPIRY * 60)

        # Send the email
        subject = "Your Askira verification code"
        html_message = render_to_string('users/email/mfa_code.html', {
            'user': user,
            'code': code,
            'expiry_minutes': MFA_EMAIL_CODE_EXPIRY
        })
        plain_message = f"Your Askira verification code is: {code}\nThis code will expire in {MFA_EMAIL_CODE_EXPIRY} minutes."

        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False
        )

        logger.info(f"Email verification code sent to {user.email}")

        return code

    except Exception as e:
        logger.error(f"Error sending verification code: {str(e)}")
        raise


def verify_email_code(user, code):
    """
    Verify an email verification code for the given user.

    Args:
        user: The user object.
        code (str): The verification code to verify.

    Returns:
        bool: True if the code is valid, False otherwise.
    """
    if not user or not code:
        return False

    try:
        cache_key = f"mfa_email_code_{user.id}"
        cached_data = cache.get(cache_key)

        if not cached_data:
            return False

        stored_code = cached_data.get('code')
        expiry_timestamp = cached_data.get('expiry')

        # Check if the code has expired
        if expiry_timestamp < timezone.now().timestamp():
            cache.delete(cache_key)
            return False

        # Check if the code matches
        if stored_code == code:
            # Delete the code from cache
            cache.delete(cache_key)
            return True

        return False

    except Exception as e:
        logger.error(f"Error verifying email code: {str(e)}")
        return False
