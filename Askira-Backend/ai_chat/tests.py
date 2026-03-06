import json
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase, APIClient
from django.contrib.auth import get_user_model
from django.conf import settings
from unittest.mock import patch, MagicMock

from .models import Chat, ChatMessage

User = get_user_model()

class ChatAPITestCase(APITestCase):
    def setUp(self):
        # Create a test user
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User'
        )

        # Create a test chat
        self.chat = Chat.objects.create(
            user=self.user,
            title='Test Chat'
        )

        # Create some test messages
        ChatMessage.objects.create(
            chat=self.chat,
            role='user',
            content='Hello, AI!'
        )

        # Set up the test client
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_create_chat(self):
        """Test creating a new chat."""
        url = reverse('chat-list')
        data = {'title': 'New Test Chat'}

        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Chat.objects.count(), 2)
        self.assertEqual(Chat.objects.get(id=response.data['id']).title, 'New Test Chat')

    def test_list_chats(self):
        """Test listing all chats for the authenticated user."""
        url = reverse('chat-list')

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Test Chat')

    @patch('openai.resources.chat.Completions.create')
    def test_send_message(self, mock_openai):
        """Test sending a message to the chat."""
        # Mock the OpenAI API response
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message = {'content': 'Hello, how can I help you?'}
        mock_openai.return_value = mock_response

        url = reverse('chat-messages', kwargs={'chat_id': self.chat.id})
        data = {'content': 'Hello, AI!'}

        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('user_message', response.data)
        self.assertIn('ai_message', response.data)
        self.assertEqual(response.data['user_message']['content'], 'Hello, AI!')
        self.assertEqual(response.data['ai_message']['content'], 'Hello, how can I help you?')

    def test_complete_chat(self):
        """Test marking a chat as completed."""
        url = reverse('chat-complete', kwargs={'pk': self.chat.id})

        response = self.client.post(url, {})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.chat.refresh_from_db()
        self.assertTrue(self.chat.is_completed)

    @patch('ai_chat.views.send_mail')
    def test_send_chat_summary(self, mock_send_mail):
        """Test sending a chat summary email."""
        # Complete the chat to trigger email
        self.chat.is_completed = True
        self.chat.save()

        # Call the view that sends the email
        url = reverse('chat-complete', kwargs={'pk': self.chat.id})
        response = self.client.post(url, {})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.chat.refresh_from_db()
        self.assertTrue(self.chat.email_sent)
        mock_send_mail.assert_called_once()

class ChatModelTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='model@test.com',
            password='testpass123'
        )

    def test_chat_creation(self):
        """Test Chat model creation."""
        chat = Chat.objects.create(
            user=self.user,
            title='Model Test Chat'
        )

        self.assertEqual(str(chat), f"{self.user.email}'s chat - Model Test Chat")
        self.assertFalse(chat.is_completed)
        self.assertFalse(chat.email_sent)

    def test_chat_message_creation(self):
        """Test ChatMessage model creation."""
        chat = Chat.objects.create(
            user=self.user,
            title='Message Test Chat'
        )

        message = ChatMessage.objects.create(
            chat=chat,
            role='user',
            content='Test message',
            metadata={'test': 'data'}
        )

        self.assertEqual(str(message), "user: Test message...")
        self.assertEqual(message.metadata, {'test': 'data'})
        self.assertIsNotNone(message.created_at)

class AuthenticationTest(APITestCase):
    """Test authentication requirements for the API."""
    def setUp(self):
        self.user = User.objects.create_user(
            email='auth@test.com',
            password='testpass123'
        )
        self.chat = Chat.objects.create(
            user=self.user,
            title='Auth Test Chat'
        )
        self.client = APIClient()

    def test_unauthenticated_access(self):
        """Test that unauthenticated users cannot access the API."""
        urls = [
            reverse('chat-list'),
            reverse('chat-detail', kwargs={'pk': self.chat.id}),
            reverse('chat-messages', kwargs={'chat_id': self.chat.id}),
            reverse('chat-complete', kwargs={'pk': self.chat.id}),
        ]

        for url in urls:
            if 'complete' in url:
                response = self.client.post(url, {})
            elif 'messages' in url:
                response = self.client.post(url, {'content': 'Test'})
            else:
                response = self.client.get(url)

            self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])

    def test_authenticated_access(self):
        """Test that authenticated users can access their own chats."""
        self.client.force_authenticate(user=self.user)

        # Test list view
        response = self.client.get(reverse('chat-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Test detail view
        response = self.client.get(reverse('chat-detail', kwargs={'pk': self.chat.id}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Test sending a message (requires a mock for the OpenAI API)
        with patch('openai.resources.chat.Completions.create') as mock_openai:
            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message = {'content': 'Test response'}
            mock_openai.return_value = mock_response

            response = self.client.post(
                reverse('chat-messages', kwargs={'chat_id': self.chat.id}),
                {'content': 'Test message'},
                format='json'
            )
            self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_user_cannot_access_other_users_chats(self):
        """Test that users can only access their own chats."""
        # Create a second user
        other_user = User.objects.create_user(
            email='other@test.com',
            password='testpass123'
        )

        # Create a chat for the other user
        other_chat = Chat.objects.create(
            user=other_user,
            title='Other User Chat'
        )

        # Authenticate as the first user
        self.client.force_authenticate(user=self.user)

        # Try to access the other user's chat
        response = self.client.get(reverse('chat-detail', kwargs={'pk': other_chat.id}))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        # Try to send a message to the other user's chat
        with patch('openai.resources.chat.Completions.create'):
            response = self.client.post(
                reverse('chat-messages', kwargs={'chat_id': other_chat.id}),
                {'content': 'Test message'},
                format='json'
            )
            self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
