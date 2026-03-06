from django.test import TestCase
from rest_framework.exceptions import APIException
from core.utils.exceptions import (
    BaseAskiraException,
    ValidationError,
    AuthenticationError,
    AuthorizationError,
    ResourceError,
    ServiceError,
    to_api_exception,
)
from unittest.mock import patch
import logging

class ExceptionsTestCase(TestCase):
    """Test cases for custom exceptions."""

    def test_base_askira_exception(self):
        """Test that BaseAskiraException works correctly."""
        # Test with default values
        exc = BaseAskiraException()
        self.assertEqual(str(exc), "An unexpected error occurred.")
        self.assertEqual(exc.code, "error")
        self.assertEqual(exc.status_code, 500)
        self.assertEqual(exc.details, {})

        # Test with custom values
        exc = BaseAskiraException(
            message="Custom error message",
            code="custom_error",
            status_code=400,
            details={"field": "error"}
        )
        self.assertEqual(str(exc), "Custom error message")
        self.assertEqual(exc.code, "custom_error")
        self.assertEqual(exc.status_code, 400)
        self.assertEqual(exc.details, {"field": "error"})

    def test_validation_error(self):
        """Test that ValidationError works correctly."""
        exc = ValidationError()
        self.assertEqual(str(exc), "Validation error.")
        self.assertEqual(exc.code, "validation_error")
        self.assertEqual(exc.status_code, 400)

        # Test with custom values
        exc = ValidationError(
            message="Invalid input",
            code="invalid_input",
            details={"field": "This field is required"}
        )
        self.assertEqual(str(exc), "Invalid input")
        self.assertEqual(exc.code, "invalid_input")
        self.assertEqual(exc.status_code, 400)
        self.assertEqual(exc.details, {"field": "This field is required"})

    def test_authentication_error(self):
        """Test that AuthenticationError works correctly."""
        exc = AuthenticationError()
        self.assertEqual(str(exc), "Authentication error.")
        self.assertEqual(exc.code, "authentication_error")
        self.assertEqual(exc.status_code, 401)

    def test_authorization_error(self):
        """Test that AuthorizationError works correctly."""
        exc = AuthorizationError()
        self.assertEqual(str(exc), "Authorization error.")
        self.assertEqual(exc.code, "authorization_error")
        self.assertEqual(exc.status_code, 403)

    def test_resource_error(self):
        """Test that ResourceError works correctly."""
        exc = ResourceError()
        self.assertEqual(str(exc), "Resource error.")
        self.assertEqual(exc.code, "resource_error")
        self.assertEqual(exc.status_code, 404)

    def test_service_error(self):
        """Test that ServiceError works correctly."""
        exc = ServiceError()
        self.assertEqual(str(exc), "Service error.")
        self.assertEqual(exc.code, "service_error")
        self.assertEqual(exc.status_code, 500)

    def test_to_dict(self):
        """Test that to_dict method returns the correct dictionary."""
        exc = ValidationError(
            message="Invalid input",
            code="invalid_input",
            details={"field": "This field is required"}
        )
        expected = {
            "code": "invalid_input",
            "message": "Invalid input",
            "details": {"field": "This field is required"}
        }
        self.assertEqual(exc.to_dict(), expected)

    def test_log(self):
        """Test that log method calls log_exception."""
        exc = ValidationError()
        context = {"request": "test_request"}

        with patch('core.utils.exceptions.log_exception') as mock_log:
            exc.log(context)
            mock_log.assert_called_once_with(exc, context, logging.ERROR)

            # Test with custom level
            exc.log(context, level=logging.WARNING)
            mock_log.assert_called_with(exc, context, logging.WARNING)

    def test_to_api_exception(self):
        """Test that to_api_exception converts exceptions to API exceptions."""
        # Test with BaseAskiraException
        exc = ValidationError(
            message="Invalid input",
            code="invalid_input",
            status_code=400
        )
        api_exc = to_api_exception(exc)

        self.assertIsInstance(api_exc, APIException)
        self.assertEqual(str(api_exc.detail), "Invalid input")
        self.assertEqual(api_exc.default_code, "invalid_input")
        self.assertEqual(api_exc.status_code, 400)

        # Test with standard exception
        std_exc = ValueError("Value error")
        api_exc = to_api_exception(std_exc)

        self.assertIsInstance(api_exc, APIException)
        self.assertEqual(str(api_exc.detail), "Value error")
