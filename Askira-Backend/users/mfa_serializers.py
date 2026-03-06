"""
Serializers for Multi-Factor Authentication (MFA) in the Askira project.

This module provides serializers for MFA setup, verification, and authentication.
"""

from rest_framework import serializers
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from .models import User
from .mfa import (
    generate_totp_secret, generate_totp_uri, generate_backup_codes,
    verify_totp_code, verify_backup_code, verify_email_code,
    send_email_verification_code
)


class MFAEnableSerializer(serializers.Serializer):
    """
    Serializer for enabling MFA for a user.
    """
    mfa_method = serializers.ChoiceField(
        choices=[
            ('totp', 'Time-based One-Time Password'),
            ('email', 'Email One-Time Password'),
            ('sms', 'SMS One-Time Password'),
        ],
        default='totp'
    )

    def validate_mfa_method(self, value):
        """
        Validate that the MFA method is supported.
        """
        if value == 'sms':
            # SMS MFA is not fully implemented yet
            raise serializers.ValidationError(
                _("SMS-based MFA is not currently supported.")
            )
        return value

    def save(self, **kwargs):
        """
        Start the MFA setup process.
        """
        user = self.context['request'].user
        mfa_method = self.validated_data['mfa_method']

        # Generate MFA setup data based on the selected method
        if mfa_method == 'totp':
            # Generate a new TOTP secret
            secret = generate_totp_secret()
            uri = generate_totp_uri(secret, user.username)

            # Store the secret temporarily (not enabled yet)
            user.mfa_secret = secret
            user.mfa_method = mfa_method
            user.save(update_fields=['mfa_secret', 'mfa_method'])

            return {
                'secret': secret,
                'uri': uri,
                'mfa_method': mfa_method,
                'requires_verification': True,
            }
        elif mfa_method == 'email':
            # Send verification email
            code = send_email_verification_code(user)

            # Store the method (not enabled yet)
            user.mfa_method = mfa_method
            user.save(update_fields=['mfa_method'])

            return {
                'mfa_method': mfa_method,
                'email': user.email,
                'requires_verification': True,
            }


class MFAVerifySerializer(serializers.Serializer):
    """
    Serializer for verifying MFA setup.
    """
    code = serializers.CharField(max_length=6, min_length=6)

    def validate(self, data):
        """
        Validate the verification code.
        """
        user = self.context['request'].user
        code = data['code']

        if not user.mfa_method:
            raise serializers.ValidationError(
                _("MFA setup has not been initiated.")
            )

        # Verify the code based on the MFA method
        if user.mfa_method == 'totp':
            if not user.mfa_secret:
                raise serializers.ValidationError(
                    _("TOTP secret not found. Please restart MFA setup.")
                )

            if not verify_totp_code(user.mfa_secret, code):
                raise serializers.ValidationError(
                    _("Invalid verification code.")
                )
        elif user.mfa_method == 'email':
            if not verify_email_code(user, code):
                raise serializers.ValidationError(
                    _("Invalid or expired verification code.")
                )

        return data

    def save(self, **kwargs):
        """
        Complete the MFA setup process.
        """
        user = self.context['request'].user

        # Generate backup codes
        backup_codes = generate_backup_codes()

        # Enable MFA
        user.mfa_enabled = True
        user.mfa_backup_codes = backup_codes
        user.mfa_last_used = timezone.now()
        user.save(update_fields=['mfa_enabled', 'mfa_backup_codes', 'mfa_last_used'])

        return {
            'mfa_enabled': True,
            'mfa_method': user.mfa_method,
            'backup_codes': backup_codes,
        }


class MFADisableSerializer(serializers.Serializer):
    """
    Serializer for disabling MFA for a user.
    """
    password = serializers.CharField(write_only=True)

    def validate_password(self, value):
        """
        Validate the user's password.
        """
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError(
                _("Invalid password.")
            )
        return value

    def save(self, **kwargs):
        """
        Disable MFA for the user.
        """
        user = self.context['request'].user

        # Disable MFA
        user.mfa_enabled = False
        user.mfa_secret = None
        user.mfa_backup_codes = None
        user.mfa_method = None
        user.save(update_fields=['mfa_enabled', 'mfa_secret', 'mfa_backup_codes', 'mfa_method'])

        return {
            'mfa_enabled': False,
        }


class MFALoginSerializer(serializers.Serializer):
    """
    Serializer for MFA login verification.
    """
    code = serializers.CharField(max_length=10)  # Allow for backup codes which are longer
    user_id = serializers.IntegerField()

    def validate(self, data):
        """
        Validate the MFA code.
        """
        try:
            user = User.objects.get(id=data['user_id'])
        except User.DoesNotExist:
            raise serializers.ValidationError(
                _("User not found.")
            )

        if not user.mfa_enabled:
            raise serializers.ValidationError(
                _("MFA is not enabled for this user.")
            )

        code = data['code']

        # Try to verify with the primary MFA method
        verified = False
        if user.mfa_method == 'totp':
            verified = verify_totp_code(user.mfa_secret, code)
        elif user.mfa_method == 'email':
            verified = verify_email_code(user, code)

        # If not verified, try backup code
        if not verified:
            verified = verify_backup_code(user, code)

        if not verified:
            raise serializers.ValidationError(
                _("Invalid verification code.")
            )

        # Update last used timestamp
        user.mfa_last_used = timezone.now()
        user.save(update_fields=['mfa_last_used'])

        # Store the user for the view to use
        self.user = user
        return data


class MFABackupCodesSerializer(serializers.Serializer):
    """
    Serializer for generating new backup codes.
    """
    password = serializers.CharField(write_only=True)

    def validate_password(self, value):
        """
        Validate the user's password.
        """
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError(
                _("Invalid password.")
            )
        return value

    def validate(self, data):
        """
        Validate that MFA is enabled.
        """
        user = self.context['request'].user
        if not user.mfa_enabled:
            raise serializers.ValidationError(
                _("MFA is not enabled for this user.")
            )
        return data

    def save(self, **kwargs):
        """
        Generate new backup codes.
        """
        user = self.context['request'].user

        # Generate new backup codes
        backup_codes = generate_backup_codes()

        # Save the new backup codes
        user.mfa_backup_codes = backup_codes
        user.save(update_fields=['mfa_backup_codes'])

        return {
            'backup_codes': backup_codes,
        }