from django.test import TestCase, RequestFactory
from django.http import HttpRequest
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError, NotFound, AuthenticationFailed
from rest_framework import status
from core.utils.errors import api_response, custom_exception_handler
import uuid
import json

class ErrorsUtilsTestCase(TestCase):
    """Test cases for error handling utilities."""

    def setUp(self):
        self.factory = RequestFactory()

    def test_api_response_success(self):
        """Test that api_response creates a successful response."""
        data = {'key': 'value'}
        message = 'Success message'
        
        response = api_response(data=data, message=message)
        
        # Convert response to dict for easier testing
        response_data = json.loads(response.content.decode('utf-8'))
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response_data['success'], True)
        self.assertEqual(response_data['message'], message)
        self.assertEqual(response_data['data'], data)
        self.assertIn('request_id', response_data)
        
    def test_api_response_error(self):
        """Test that api_response creates an error response."""
        message = 'Error message'
        
        response = api_response(
            message=message,
            status_code=status.HTTP_400_BAD_REQUEST,
            success=False
        )
        
        # Convert response to dict for easier testing
        response_data = json.loads(response.content.decode('utf-8'))
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response_data['success'], False)
        self.assertEqual(response_data['message'], message)
        self.assertIsNone(response_data['data'])
        self.assertIn('request_id', response_data)
        
    def test_api_response_with_meta(self):
        """Test that api_response includes metadata."""
        data = {'key': 'value'}
        meta = {'total': 10, 'page': 1}
        
        response = api_response(data=data, meta=meta)
        
        # Convert response to dict for easier testing
        response_data = json.loads(response.content.decode('utf-8'))
        
        self.assertEqual(response_data['meta'], meta)
        
    def test_custom_exception_handler_drf_exception(self):
        """Test that custom_exception_handler handles DRF exceptions."""
        # Create a request with a request ID
        request = HttpRequest()
        request.META = {'HTTP_X_REQUEST_ID': 'test-request-id'}
        
        # Create a validation error
        detail = {'field': ['This field is required.']}
        exc = ValidationError(detail=detail)
        
        # Handle the exception
        response = custom_exception_handler(exc, {'request': request})
        
        # Convert response to dict for easier testing
        response_data = json.loads(response.content.decode('utf-8'))
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response_data['success'], False)
        self.assertEqual(response_data['data'], detail)
        self.assertEqual(response_data['meta']['request_id'], 'test-request-id')
        
    def test_custom_exception_handler_not_found(self):
        """Test that custom_exception_handler handles NotFound exceptions."""
        # Create a request
        request = HttpRequest()
        request.META = {}
        
        # Create a not found error
        exc = NotFound("Resource not found")
        
        # Handle the exception
        response = custom_exception_handler(exc, {'request': request})
        
        # Convert response to dict for easier testing
        response_data = json.loads(response.content.decode('utf-8'))
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response_data['success'], False)
        self.assertEqual(response_data['message'], "Resource not found")
        self.assertIn('request_id', response_data['meta'])
        
    def test_custom_exception_handler_authentication_failed(self):
        """Test that custom_exception_handler handles AuthenticationFailed exceptions."""
        # Create a request
        request = HttpRequest()
        request.META = {}
        
        # Create an authentication error
        exc = AuthenticationFailed("Invalid credentials")
        
        # Handle the exception
        response = custom_exception_handler(exc, {'request': request})
        
        # Convert response to dict for easier testing
        response_data = json.loads(response.content.decode('utf-8'))
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(response_data['success'], False)
        self.assertEqual(response_data['message'], "Invalid credentials")
        self.assertIn('request_id', response_data['meta'])
        
    def test_custom_exception_handler_unhandled_exception(self):
        """Test that custom_exception_handler handles unhandled exceptions."""
        # Create a request
        request = HttpRequest()
        request.META = {}
        
        # Create an unhandled exception
        exc = ValueError("Something went wrong")
        
        # Handle the exception
        response = custom_exception_handler(exc, {'request': request})
        
        # Convert response to dict for easier testing
        response_data = json.loads(response.content.decode('utf-8'))
        
        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(response_data['success'], False)
        self.assertIn('request_id', response_data['meta'])
        
        # In debug mode, the error message would be included
        # In production, a generic message would be used
        # Since we can't easily control DEBUG setting in tests, we'll just check that there is a message
        self.assertIn('message', response_data)
        
    def test_custom_exception_handler_sensitive_data(self):
        """Test that custom_exception_handler sanitizes sensitive information."""
        # Create a request
        request = HttpRequest()
        request.META = {}
        
        # Create a validation error with sensitive fields
        detail = {
            'username': ['This field is required.'],
            'password': ['This field is required.'],
            'token': ['This field is required.'],
            'key': ['This field is required.'],
            'secret': ['This field is required.'],
            'credential': ['This field is required.'],
        }
        exc = ValidationError(detail=detail)
        
        # Handle the exception
        response = custom_exception_handler(exc, {'request': request})
        
        # Convert response to dict for easier testing
        response_data = json.loads(response.content.decode('utf-8'))
        
        # Check that sensitive fields are not included in the response
        self.assertIn('username', response_data['data'])
        self.assertNotIn('password', response_data['data'])
        self.assertNotIn('token', response_data['data'])
        self.assertNotIn('key', response_data['data'])
        self.assertNotIn('secret', response_data['data'])
        self.assertNotIn('credential', response_data['data'])