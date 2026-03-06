"""
Custom error handling utilities.

This module provides utilities for handling errors in a consistent way,
particularly for REST API responses.
"""

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import logging
import uuid
import traceback
from django.conf import settings
from django.http import JsonResponse
from rest_framework.request import Request

# Configure logging
logger = logging.getLogger(__name__)

def api_response(data=None, message=None, status_code=status.HTTP_200_OK, success=True, meta=None, request=None):
    """
    Utility function to standardize API responses.

    Args:
        data: The response data
        message: Optional message string
        status_code: HTTP status code
        success: Boolean indicating if the request was successful
        meta: Optional metadata dictionary (pagination info, etc.)
        request: The request object (optional, used to determine if DRF Response should be used)

    Returns:
        Response or JsonResponse object with standardized format
    """
    response_data = {
        'success': success,
        'message': message,
        'data': data,
    }

    # Add metadata if provided
    if meta:
        response_data['meta'] = meta

    # Add request ID for tracking
    response_data['request_id'] = str(uuid.uuid4())

    # If called from a DRF view, return DRF Response
    if request is not None and isinstance(request, Request):
        return Response(response_data, status=status_code)
    # Otherwise, return Django JsonResponse
    return JsonResponse(response_data, status=status_code)


def custom_exception_handler(exc, context):
    """
    Custom exception handler for Django REST Framework that ensures sensitive information is not exposed.

    This function extends DRF's default exception handler to provide standardized error responses
    while ensuring that sensitive information is properly sanitized. It handles both expected
    exceptions (those handled by DRF) and unexpected exceptions (those that would normally result
    in a 500 error).

    Args:
        exc (Exception): The exception that was raised
        context (dict): The context of the exception, including the request

    Returns:
        Response: A standardized API response with appropriate error details

    Security Features:
        1. Sanitizes sensitive fields (password, token, key, secret, credential)
        2. Provides generic error messages for unhandled exceptions
        3. Includes request ID for tracking errors without exposing implementation details
        4. Uses consistent response format for all errors

    Note:
        This handler must be registered in the Django REST Framework settings:
        REST_FRAMEWORK = {
            'EXCEPTION_HANDLER': 'core.utils.errors.custom_exception_handler',
            ...
        }
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)

    # Get or generate request ID
    request_id = context['request'].META.get('HTTP_X_REQUEST_ID', str(uuid.uuid4()))

    # If response is None, there was an unhandled exception
    if response is None:
        # Log the full exception details with traceback
        logger.error(
            f"Unhandled exception occurred - Request ID: {request_id}\n"
            f"Exception: {exc}\n"
            f"Traceback: {traceback.format_exc()}"
        )

        return api_response(
            data=None,
            message=str(exc) if settings.DEBUG else "An unexpected error occurred. Please try again later.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            success=False,
            meta={'request_id': request_id},
            request=context.get('request') if context and 'request' in context else None
        )

    # For handled exceptions, ensure no sensitive information is exposed
    error_data = None
    error_message = str(exc)

    if hasattr(exc, 'detail'):
        if isinstance(exc.detail, dict):
            sanitized_detail = {}
            for key, value in exc.detail.items():
                if key.lower() not in ['password', 'token', 'key', 'secret', 'credential']:
                    sanitized_detail[key] = value

            if not sanitized_detail:
                error_message = "Validation error occurred"
            else:
                error_message = "Validation error"
                error_data = sanitized_detail
        else:
            error_message = str(exc.detail)

    # Log the handled exception
    logger.error(
        f"Handled exception occurred - Request ID: {request_id}\n"
        f"Exception Type: {type(exc).__name__}\n"
        f"Message: {error_message}"
    )

    return api_response(
        data=error_data,
        message=error_message,
        status_code=response.status_code,
        success=False,
        meta={'request_id': request_id},
        request=context.get('request') if context and 'request' in context else None
    )