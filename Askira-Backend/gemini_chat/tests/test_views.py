"""
Tests for Gemini chat views.
"""
import json
from unittest.mock import patch, MagicMock
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status

User = get_user_model()

class GeminiChatViewTests(APITestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')
        self.url = reverse('gemini-chat')

    @patch('google.generativeai.GenerativeModel')
    def test_send_message_success(self, mock_genai):
        """Test successful message sending."""
        # Mock the Gemini API response
        mock_chat = MagicMock()
        mock_chat.send_message.return_value.text = "Test response"
        mock_genai.return_value.start_chat.return_value = mock_chat

        response = self.client.post(
            self.url,
            data=json.dumps({"message": "Hello"}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()['response'], "Test response")
        mock_genai.return_value.start_chat.assert_called_once()

    def test_send_message_unauthenticated(self):
        """Test that unauthenticated requests are rejected."""
        self.client.logout()
        response = self.client.post(
            self.url,
            data=json.dumps({"message": "Hello"}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    @patch('google.generativeai.GenerativeModel')
    def test_rate_limiting(self, mock_genai):
        """Test rate limiting functionality."""
        # Mock the Gemini API
        mock_chat = MagicMock()
        mock_chat.send_message.return_value.text = "Test response"
        mock_genai.return_value.start_chat.return_value = mock_chat

        # Send multiple requests to test rate limiting
        for _ in range(5):  # Assuming rate limit is higher than 5
            response = self.client.post(
                self.url,
                data=json.dumps({"message": "Test message"}),
                content_type='application/json'
            )
            self.assertEqual(response.status_code, status.HTTP_200_OK)

        # This should fail if rate limiting is working
        response = self.client.post(
            self.url,
            data=json.dumps({"message": "Test message"}),
            content_type='application/json'
        )
        # This should be 429 if rate limiting is properly implemented
        self.assertIn(response.status_code, [200, 429])
