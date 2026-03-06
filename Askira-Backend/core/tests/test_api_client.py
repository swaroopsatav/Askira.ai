"""
Tests for the API client utilities.

This module contains tests for the API client utilities in core/utils/api_client.py.
"""
import unittest
from unittest.mock import patch, MagicMock
from django.test import TestCase
from django.conf import settings

from core.utils.api_client import (
    APIClient, 
    APIClientError, 
    RetryableAPIError, 
    OpenAIClient
)

class APIClientTests(TestCase):
    """Tests for the base APIClient class."""
    
    def test_call_with_retry_success(self):
        """Test that call_with_retry returns success on first try."""
        # Create a subclass that implements _make_request
        class TestClient(APIClient):
            def _make_request(self, *args, **kwargs):
                return "success"
        
        client = TestClient()
        success, response = client.call_with_retry("test")
        
        self.assertTrue(success)
        self.assertEqual(response, "success")
    
    def test_call_with_retry_retryable_error(self):
        """Test that call_with_retry retries on RetryableAPIError."""
        # Create a subclass that implements _make_request
        class TestClient(APIClient):
            def __init__(self, max_retries=3):
                super().__init__(max_retries)
                self.attempts = 0
            
            def _make_request(self, *args, **kwargs):
                self.attempts += 1
                if self.attempts < 2:
                    raise RetryableAPIError("Retryable error")
                return "success after retry"
        
        client = TestClient(max_retries=3)
        success, response = client.call_with_retry("test")
        
        self.assertTrue(success)
        self.assertEqual(response, "success after retry")
        self.assertEqual(client.attempts, 2)
    
    def test_call_with_retry_max_retries_exceeded(self):
        """Test that call_with_retry fails after max retries."""
        # Create a subclass that implements _make_request
        class TestClient(APIClient):
            def __init__(self, max_retries=3):
                super().__init__(max_retries)
                self.attempts = 0
            
            def _make_request(self, *args, **kwargs):
                self.attempts += 1
                raise RetryableAPIError("Retryable error")
        
        client = TestClient(max_retries=2)
        success, response = client.call_with_retry("test")
        
        self.assertFalse(success)
        self.assertIn("Failed after 2 attempts", response)
        self.assertEqual(client.attempts, 2)
    
    def test_call_with_retry_non_retryable_error(self):
        """Test that call_with_retry doesn't retry on APIClientError."""
        # Create a subclass that implements _make_request
        class TestClient(APIClient):
            def __init__(self, max_retries=3):
                super().__init__(max_retries)
                self.attempts = 0
            
            def _make_request(self, *args, **kwargs):
                self.attempts += 1
                raise APIClientError("Non-retryable error")
        
        client = TestClient(max_retries=3)
        success, response = client.call_with_retry("test")
        
        self.assertFalse(success)
        self.assertIn("API error", response)
        self.assertEqual(client.attempts, 1)

class OpenAIClientTests(TestCase):
    """Tests for the OpenAIClient class."""
    
    @patch('core.utils.api_client.OpenAI')
    def test_chat_completion_success(self, mock_openai):
        """Test that chat_completion returns success on successful API call."""
        # Set up the mock
        mock_client = MagicMock()
        mock_openai.return_value = mock_client
        
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "AI response"
        mock_client.chat.completions.create.return_value = mock_response
        
        # Create the client and call chat_completion
        client = OpenAIClient(api_key="test_key")
        success, response = client.chat_completion([{"role": "user", "content": "Hello"}])
        
        # Verify the results
        self.assertTrue(success)
        self.assertEqual(response, "AI response")
        
        # Verify the API was called with the correct parameters
        mock_client.chat.completions.create.assert_called_once()
        args, kwargs = mock_client.chat.completions.create.call_args
        self.assertEqual(kwargs['messages'], [{"role": "user", "content": "Hello"}])
    
    @patch('core.utils.api_client.OpenAI')
    def test_chat_completion_retryable_error(self, mock_openai):
        """Test that chat_completion retries on OpenAIError."""
        # Set up the mock
        mock_client = MagicMock()
        mock_openai.return_value = mock_client
        
        # Make the first call raise an error, then succeed
        mock_openai_error = MagicMock()
        mock_client.chat.completions.create.side_effect = [
            mock_openai_error,
            MagicMock(choices=[MagicMock(message=MagicMock(content="AI response after retry"))])
        ]
        
        # Create the client and call chat_completion
        client = OpenAIClient(api_key="test_key", max_retries=2)
        success, response = client.chat_completion([{"role": "user", "content": "Hello"}])
        
        # Verify the results
        self.assertTrue(success)
        self.assertEqual(response, "AI response after retry")
        
        # Verify the API was called twice
        self.assertEqual(mock_client.chat.completions.create.call_count, 2)
    
    @patch('core.utils.api_client.OpenAI')
    def test_chat_completion_max_retries_exceeded(self, mock_openai):
        """Test that chat_completion fails after max retries."""
        # Set up the mock
        mock_client = MagicMock()
        mock_openai.return_value = mock_client
        
        # Make all calls raise an error
        mock_openai_error = MagicMock()
        mock_client.chat.completions.create.side_effect = mock_openai_error
        
        # Create the client and call chat_completion
        client = OpenAIClient(api_key="test_key", max_retries=2)
        success, response = client.chat_completion([{"role": "user", "content": "Hello"}])
        
        # Verify the results
        self.assertFalse(success)
        self.assertIn("Failed after 2 attempts", response)
        
        # Verify the API was called twice
        self.assertEqual(mock_client.chat.completions.create.call_count, 2)
    
    def test_get_ai_parameters(self):
        """Test that get_ai_parameters returns the correct parameters."""
        client = OpenAIClient(api_key="test_key")
        params = client.get_ai_parameters()
        
        # Verify the parameters
        self.assertIsInstance(params, dict)
        self.assertIn('model', params)
        self.assertIn('max_tokens', params)
        self.assertIn('temperature', params)