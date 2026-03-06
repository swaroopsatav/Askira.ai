from django.test import TestCase, RequestFactory
from django.http import HttpRequest
from core.utils.logging_utils import (
    get_request_id,
    log_exception,
    log_function_call,
)
from unittest.mock import patch, MagicMock
import logging
import uuid
import time

class LoggingUtilsTestCase(TestCase):
    """Test cases for logging utilities."""

    def setUp(self):
        self.factory = RequestFactory()
        self.logger = logging.getLogger('core.utils.logging_utils')

    def test_get_request_id_from_request(self):
        """Test that get_request_id extracts request ID from request."""
        request = HttpRequest()
        request_id = str(uuid.uuid4())
        request.META = {'HTTP_X_REQUEST_ID': request_id}
        
        result = get_request_id(request)
        
        self.assertEqual(result, request_id)
        
    def test_get_request_id_generate(self):
        """Test that get_request_id generates a new request ID if not in request."""
        request = HttpRequest()
        request.META = {}
        
        result = get_request_id(request)
        
        # Should be a valid UUID
        try:
            uuid_obj = uuid.UUID(result)
            is_valid_uuid = True
        except ValueError:
            is_valid_uuid = False
            
        self.assertTrue(is_valid_uuid)
        
    def test_get_request_id_no_request(self):
        """Test that get_request_id generates a new request ID if no request."""
        result = get_request_id()
        
        # Should be a valid UUID
        try:
            uuid_obj = uuid.UUID(result)
            is_valid_uuid = True
        except ValueError:
            is_valid_uuid = False
            
        self.assertTrue(is_valid_uuid)
        
    def test_log_exception(self):
        """Test that log_exception logs exceptions correctly."""
        exc = ValueError("Test exception")
        context = {'key': 'value'}
        request_id = str(uuid.uuid4())
        
        with patch('core.utils.logging_utils.logger') as mock_logger:
            with patch('core.utils.logging_utils.get_request_id', return_value=request_id):
                log_exception(exc, context)
                
                # Verify logger.log was called with the right arguments
                mock_logger.log.assert_called_once()
                args, kwargs = mock_logger.log.call_args
                
                # Check log level
                self.assertEqual(args[0], logging.ERROR)
                
                # Check log message contains exception info
                self.assertIn("Exception occurred", args[1])
                self.assertIn("Test exception", args[1])
                self.assertIn(request_id, args[1])
                
                # Check extra data
                self.assertEqual(kwargs['extra']['request_id'], request_id)
                self.assertEqual(kwargs['extra']['exception_type'], 'ValueError')
                self.assertEqual(kwargs['extra']['exception_message'], 'Test exception')
                self.assertEqual(kwargs['extra']['context'], context)
                
    def test_log_function_call_decorator(self):
        """Test that log_function_call decorator logs function calls."""
        # Define a test function with the decorator
        @log_function_call
        def test_function(arg1, arg2, kwarg1=None, kwarg2=None):
            return f"{arg1}-{arg2}-{kwarg1}-{kwarg2}"
        
        with patch('core.utils.logging_utils.logger') as mock_logger:
            # Call the function
            result = test_function("value1", "value2", kwarg1="kwvalue1", kwarg2="kwvalue2")
            
            # Verify the function was called and returned the expected result
            self.assertEqual(result, "value1-value2-kwvalue1-kwvalue2")
            
            # Verify logger.log was called for the function call
            self.assertEqual(mock_logger.log.call_count, 2)  # Once for call, once for completion
            
            # Check the first call (function call)
            args1, kwargs1 = mock_logger.log.call_args_list[0]
            self.assertEqual(args1[0], logging.DEBUG)  # Default level is DEBUG
            self.assertIn("Calling", args1[1])
            self.assertIn("test_function", args1[1])
            
            # Check the second call (function completion)
            args2, kwargs2 = mock_logger.log.call_args_list[1]
            self.assertEqual(args2[0], logging.DEBUG)
            self.assertIn("completed", args2[1])
            self.assertIn("test_function", args2[1])
            
    def test_log_function_call_with_args(self):
        """Test that log_function_call logs function arguments."""
        # Define a test function with the decorator that logs arguments
        @log_function_call(log_args=True)
        def test_function(arg1, arg2, kwarg1=None, kwarg2=None):
            return f"{arg1}-{arg2}-{kwarg1}-{kwarg2}"
        
        with patch('core.utils.logging_utils.logger') as mock_logger:
            # Call the function
            result = test_function("value1", "value2", kwarg1="kwvalue1", kwarg2="kwvalue2")
            
            # Verify logger.log was called with argument info
            args, kwargs = mock_logger.log.call_args_list[0]
            
            # Check that arguments are included in the log message
            self.assertIn("Args:", args[1])
            self.assertIn("Kwargs:", args[1])
            self.assertIn("value1", args[1])
            self.assertIn("value2", args[1])
            self.assertIn("kwvalue1", args[1])
            self.assertIn("kwvalue2", args[1])
            
    def test_log_function_call_with_result(self):
        """Test that log_function_call logs function results."""
        # Define a test function with the decorator that logs results
        @log_function_call(log_result=True)
        def test_function():
            return "test_result"
        
        with patch('core.utils.logging_utils.logger') as mock_logger:
            # Call the function
            result = test_function()
            
            # Verify logger.log was called with result info
            args, kwargs = mock_logger.log.call_args_list[1]  # Second call has the result
            
            # Check that result is included in the log message
            self.assertIn("returned:", args[1])
            self.assertIn("test_result", args[1])
            
    def test_log_function_call_with_exception(self):
        """Test that log_function_call logs exceptions."""
        # Define a test function with the decorator that raises an exception
        @log_function_call
        def test_function():
            raise ValueError("Test exception")
        
        with patch('core.utils.logging_utils.logger') as mock_logger:
            # Call the function and catch the exception
            try:
                test_function()
            except ValueError:
                pass
            
            # Verify logger.error was called with exception info
            mock_logger.error.assert_called_once()
            args, kwargs = mock_logger.error.call_args
            
            # Check that exception info is included in the log message
            self.assertIn("raised ValueError", args[0])
            self.assertIn("Test exception", args[0])
            
            # Check extra data
            self.assertEqual(kwargs['extra']['exception_type'], 'ValueError')
            self.assertEqual(kwargs['extra']['exception_message'], 'Test exception')
            
    def test_log_function_call_with_sensitive_data(self):
        """Test that log_function_call sanitizes sensitive information."""
        # Define a test function with the decorator that logs arguments
        @log_function_call(log_args=True)
        def test_function(username, password, token, key, secret, credential):
            return "result"
        
        with patch('core.utils.logging_utils.logger') as mock_logger:
            # Call the function with sensitive data
            result = test_function(
                "testuser",
                "testpass",
                "testtoken",
                "testkey",
                "testsecret",
                "testcredential"
            )
            
            # Verify logger.log was called
            args, kwargs = mock_logger.log.call_args_list[0]
            
            # Check that sensitive data is sanitized in the log message
            self.assertIn("testuser", args[1])  # Username should be logged
            self.assertNotIn("testpass", args[1])  # Password should be sanitized
            self.assertNotIn("testtoken", args[1])  # Token should be sanitized
            self.assertNotIn("testkey", args[1])  # Key should be sanitized
            self.assertNotIn("testsecret", args[1])  # Secret should be sanitized
            self.assertNotIn("testcredential", args[1])  # Credential should be sanitized
            self.assertIn("********", args[1])  # Sanitized values should be replaced with asterisks