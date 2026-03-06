"""
Exception handling utilities for the Askira project.

This module provides standardized exception classes and handling utilities
to ensure consistent error handling across the application.
"""
import logging
from django.utils.translation import gettext_lazy as _
from rest_framework import status
from rest_framework.exceptions import APIException

from .logging_utils import log_exception

# Set up logger
logger = logging.getLogger(__name__)

class BaseAskiraException(Exception):
    """
    Base exception class for all Askira-specific exceptions.
    
    This class provides a standardized way to handle exceptions with
    error codes, messages, and HTTP status codes.
    """
    default_message = _("An unexpected error occurred.")
    default_code = "error"
    default_status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    
    def __init__(self, message=None, code=None, status_code=None, details=None):
        """
        Initialize the exception.
        
        Args:
            message (str, optional): Error message
            code (str, optional): Error code
            status_code (int, optional): HTTP status code
            details (dict, optional): Additional error details
        """
        self.message = message or self.default_message
        self.code = code or self.default_code
        self.status_code = status_code or self.default_status_code
        self.details = details or {}
        
        super().__init__(self.message)
        
    def to_dict(self):
        """
        Convert the exception to a dictionary representation.
        
        Returns:
            dict: Dictionary representation of the exception
        """
        error_dict = {
            'code': self.code,
            'message': str(self.message),
        }
        
        if self.details:
            error_dict['details'] = self.details
            
        return error_dict
        
    def log(self, context=None, level=logging.ERROR):
        """
        Log the exception with standardized formatting.
        
        Args:
            context: Optional context dictionary
            level: Logging level
        """
        log_exception(self, context, level)

# Validation Exceptions
class ValidationError(BaseAskiraException):
    """Exception raised for validation errors."""
    default_message = _("Validation error.")
    default_code = "validation_error"
    default_status_code = status.HTTP_400_BAD_REQUEST

class InvalidInputError(ValidationError):
    """Exception raised for invalid input data."""
    default_message = _("Invalid input data.")
    default_code = "invalid_input"

class MissingRequiredFieldError(ValidationError):
    """Exception raised when a required field is missing."""
    default_message = _("Required field is missing.")
    default_code = "missing_required_field"

# Authentication Exceptions
class AuthenticationError(BaseAskiraException):
    """Exception raised for authentication errors."""
    default_message = _("Authentication error.")
    default_code = "authentication_error"
    default_status_code = status.HTTP_401_UNAUTHORIZED

class InvalidCredentialsError(AuthenticationError):
    """Exception raised for invalid credentials."""
    default_message = _("Invalid credentials.")
    default_code = "invalid_credentials"

class TokenExpiredError(AuthenticationError):
    """Exception raised when a token has expired."""
    default_message = _("Token has expired.")
    default_code = "token_expired"

# Authorization Exceptions
class AuthorizationError(BaseAskiraException):
    """Exception raised for authorization errors."""
    default_message = _("Authorization error.")
    default_code = "authorization_error"
    default_status_code = status.HTTP_403_FORBIDDEN

class PermissionDeniedError(AuthorizationError):
    """Exception raised when permission is denied."""
    default_message = _("Permission denied.")
    default_code = "permission_denied"

class InsufficientRoleError(AuthorizationError):
    """Exception raised when the user's role is insufficient."""
    default_message = _("Insufficient role.")
    default_code = "insufficient_role"

# Resource Exceptions
class ResourceError(BaseAskiraException):
    """Exception raised for resource errors."""
    default_message = _("Resource error.")
    default_code = "resource_error"
    default_status_code = status.HTTP_404_NOT_FOUND

class ResourceNotFoundError(ResourceError):
    """Exception raised when a resource is not found."""
    default_message = _("Resource not found.")
    default_code = "resource_not_found"

class ResourceAlreadyExistsError(ResourceError):
    """Exception raised when a resource already exists."""
    default_message = _("Resource already exists.")
    default_code = "resource_already_exists"
    default_status_code = status.HTTP_409_CONFLICT

# Service Exceptions
class ServiceError(BaseAskiraException):
    """Exception raised for service errors."""
    default_message = _("Service error.")
    default_code = "service_error"
    default_status_code = status.HTTP_500_INTERNAL_SERVER_ERROR

class ExternalServiceError(ServiceError):
    """Exception raised for external service errors."""
    default_message = _("External service error.")
    default_code = "external_service_error"

class DatabaseError(ServiceError):
    """Exception raised for database errors."""
    default_message = _("Database error.")
    default_code = "database_error"

# API Exceptions
class AskiraAPIException(APIException):
    """
    Base API exception for REST framework.
    
    This class extends DRF's APIException to provide standardized error responses.
    """
    default_detail = _("An unexpected error occurred.")
    default_code = "error"
    
    def __init__(self, detail=None, code=None, status_code=None):
        """
        Initialize the API exception.
        
        Args:
            detail: Error detail
            code: Error code
            status_code: HTTP status code
        """
        self.status_code = status_code or self.status_code
        super().__init__(detail, code)
        
        # Log the exception
        log_exception(self, {'detail': detail, 'code': code, 'status_code': status_code})

# Function to convert exceptions to API exceptions
def to_api_exception(exc):
    """
    Convert a BaseAskiraException to an AskiraAPIException.
    
    Args:
        exc: The exception to convert
        
    Returns:
        AskiraAPIException: The converted exception
    """
    if isinstance(exc, BaseAskiraException):
        return AskiraAPIException(
            detail=str(exc.message),
            code=exc.code,
            status_code=exc.status_code
        )
    return AskiraAPIException(detail=str(exc))