"""
Tests for subscription serializers.
"""

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework import status

from subscriptions.models import Plan, Subscription
from subscriptions.serializers import SubscriptionSerializer

User = get_user_model()

class SubscriptionSerializerTest(TestCase):
    """
    Test cases for subscription serializers.
    """
    
    def setUp(self):
        """
        Set up test data.
        """
        # Create test user
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword'
        )
        
        # Create test plans with different limit types
        self.total_limit_plan = Plan.objects.create(
            name='Total Limit Plan',
            slug='total-limit',
            price=9.99,
            billing_cycle='monthly',
            description='Plan with total chat limit',
            features={'feature1': 'basic'},
            chat_messages_limit=100,
            chat_limit_type='total'
        )
        
        self.daily_limit_plan = Plan.objects.create(
            name='Daily Limit Plan',
            slug='daily-limit',
            price=19.99,
            billing_cycle='monthly',
            description='Plan with daily chat limit',
            features={'feature1': 'premium'},
            chat_messages_limit=20,
            chat_limit_type='daily'
        )
        
        # Create subscriptions for the user
        self.total_limit_subscription = Subscription.objects.create(
            user=self.user,
            plan=self.total_limit_plan,
            status='active',
            chat_messages_used=30  # Used 30 out of 100
        )
        
        self.daily_limit_subscription = Subscription.objects.create(
            user=self.user,
            plan=self.daily_limit_plan,
            status='active'
        )
        
        # Set up API client
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
    
    def test_remaining_chats_total_limit(self):
        """
        Test that the remaining_chats field is correctly calculated for a plan with a total limit.
        """
        serializer = SubscriptionSerializer(self.total_limit_subscription)
        data = serializer.data
        
        # Check that remaining_chats is included in the serialized data
        self.assertIn('remaining_chats', data)
        
        # Check that remaining_chats is correctly calculated (100 - 30 = 70)
        self.assertEqual(data['remaining_chats'], 70)
    
    def test_remaining_chats_daily_limit_no_usage(self):
        """
        Test that the remaining_chats field is correctly calculated for a plan with a daily limit
        when the user hasn't used any chats today.
        """
        # Ensure the user hasn't chatted today
        self.user.last_chat_date = None
        self.user.daily_chat_messages_used = 0
        self.user.save()
        
        serializer = SubscriptionSerializer(self.daily_limit_subscription)
        data = serializer.data
        
        # Check that remaining_chats is included in the serialized data
        self.assertIn('remaining_chats', data)
        
        # Check that remaining_chats is the full daily limit (20)
        self.assertEqual(data['remaining_chats'], 20)
    
    def test_remaining_chats_daily_limit_with_usage(self):
        """
        Test that the remaining_chats field is correctly calculated for a plan with a daily limit
        when the user has used some chats today.
        """
        # Set the user's daily chat usage
        today = timezone.now().date()
        self.user.last_chat_date = today
        self.user.daily_chat_messages_used = 5
        self.user.save()
        
        serializer = SubscriptionSerializer(self.daily_limit_subscription)
        data = serializer.data
        
        # Check that remaining_chats is included in the serialized data
        self.assertIn('remaining_chats', data)
        
        # Check that remaining_chats is correctly calculated (20 - 5 = 15)
        self.assertEqual(data['remaining_chats'], 15)
    
    def test_remaining_chats_api_endpoint(self):
        """
        Test that the remaining_chats field is included in the API response.
        """
        # Get the URL for the current subscription
        url = '/api/subscriptions/current/'
        
        # Make the request
        response = self.client.get(url)
        
        # Check response
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('remaining_chats', response.data)