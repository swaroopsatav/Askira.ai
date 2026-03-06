from django.core.exceptions import ValidationError
import re


class PasswordStrengthValidator:
    """
    Validate that the password meets minimum complexity requirements:
    - At least one uppercase letter 
    - At least one lowercase letter
    - At least one digit
    - At least one special character
    """

    def __init__(self, min_length=8):
        if not isinstance(min_length, int) or min_length < 1:
            raise ValueError("min_length must be a positive integer")
        self.min_length = min_length

    def validate(self, password, user=None):
        if not isinstance(password, str):
            raise ValidationError(
                "Password must be a string.",
                code='invalid_password_type',
            )

        if len(password) < self.min_length:
            raise ValidationError(
                f"This password is too short. It must contain at least {self.min_length} characters.",
                code='password_too_short',
            )

        if not re.search(r'[A-Z]', password):
            raise ValidationError(
                "Password must contain at least one uppercase letter.",
                code='password_no_upper',
            )

        if not re.search(r'[a-z]', password):
            raise ValidationError(
                "Password must contain at least one lowercase letter.",
                code='password_no_lower',
            )

        if not re.search(r'[0-9]', password):
            raise ValidationError(
                "Password must contain at least one digit.",
                code='password_no_digit',
            )

        if not re.search(r'[^A-Za-z0-9]', password):
            raise ValidationError(
                "Password must contain at least one special character.",
                code='password_no_special',
            )

    def get_help_text(self):
        return """
        Your password must contain at least:
        * {0} characters
        * One uppercase letter
        * One lowercase letter  
        * One digit
        * One special character
        """.format(self.min_length)
