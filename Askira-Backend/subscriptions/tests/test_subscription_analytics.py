"""
Tests for subscription analytics functionality.
"""

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework import status
from datetime import timedelta

from subscriptions.models import Plan, Subscription
from subscriptions.analytics import SubscriptionEvent, track_subscription_event, get_subscription_metrics

User = get_user_model()

class SubscriptionAnalyticsTest(TestCase):
    """
    Test cases for subscription analytics functionality.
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
        
        # Create admin user for analytics access
        self.admin_user = User.objects.create_superuser(
            username='adminuser',
            email='admin@example.com',
            password='adminpassword'
        )
        
        # Create test plans
        self.basic_plan = Plan.objects.create(
            name='Basic Plan',
            slug='basic',
            price=9.99,
            billing_cycle='monthly',
            description='Basic plan for testing',
            features={'feature1': 'basic', 'feature2': 'basic'},
            chat_messages_limit=100
        )
        
        self.premium_plan = Plan.objects.create(
            name='Premium Plan',
            slug='premium',
            price=19.99,
            billing_cycle='monthly',
            description='Premium plan for testing',
            features={'feature1': 'premium', 'feature2': 'premium', 'feature3': 'premium'},
            chat_messages_limit=500
        )
        
        # Create a subscription for the user
        self.subscription = Subscription.objects.create(
            user=self.user,
            plan=self.basic_plan,
            status='active',
            start_date=timezone.now() - timedelta(days=30),
            current_period_start=timezone.now() - timedelta(days=30),
            current_period_end=timezone.now() + timedelta(days=30)
        )
        
        # Set up API client
        self.client = APIClient()
    
    def test_track_subscription_event(self):
        """
        Test tracking a subscription event.
        """
        # Track a subscription created event
        event = track_subscription_event(
            user=self.user,
            event_type='created',
            subscription=self.subscription,
            new_plan=self.basic_plan
        )
        
        # Check that the event was created
        self.assertIsNotNone(event)
        self.assertEqual(event.user, self.user)
        self.assertEqual(event.subscription, self.subscription)
        self.assertEqual(event.event_type, 'created')
        self.assertEqual(event.new_plan, self.basic_plan)
        
        # Track a subscription upgraded event
        event = track_subscription_event(
            user=self.user,
            event_type='upgraded',
            subscription=self.subscription,
            previous_plan=self.basic_plan,
            new_plan=self.premium_plan
        )
        
        # Check that the event was created
        self.assertIsNotNone(event)
        self.assertEqual(event.user, self.user)
        self.assertEqual(event.subscription, self.subscription)
        self.assertEqual(event.event_type, 'upgraded')
        self.assertEqual(event.previous_plan, self.basic_plan)
        self.assertEqual(event.new_plan, self.premium_plan)
    
    def test_get_subscription_metrics(self):
        """
        Test getting subscription metrics.
        """
        # Create some subscription events
        track_subscription_event(
            user=self.user,
            event_type='created',
            subscription=self.subscription,
            new_plan=self.basic_plan
        )
        
        track_subscription_event(
            user=self.user,
            event_type='upgraded',
            subscription=self.subscription,
            previous_plan=self.basic_plan,
            new_plan=self.premium_plan
        )
        
        # Get metrics
        metrics = get_subscription_metrics()
        
        # Check metrics
        self.assertEqual(metrics['new_subscriptions'], 1)
        self.assertEqual(metrics['upgrades'], 1)
        self.assertEqual(metrics['downgrades'], 0)
        self.assertIn('plan_distribution', metrics)
    
    def test_analytics_api_endpoint(self):
        """
        Test the analytics API endpoint.
        """
        # Create some subscription events
        track_subscription_event(
            user=self.user,
            event_type='created',
            subscription=self.subscription,
            new_plan=self.basic_plan
        )
        
        # Authenticate as admin
        self.client.force_authenticate(user=self.admin_user)
        
        # Get analytics data
        url = '/api/v1/subscriptions/analytics/'
        response = self.client.get(url)
        
        # Check response
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('new_subscriptions', response.data)
        self.assertIn('plan_distribution', response.data)
        self.assertIn('active_subscriptions', response.data)
        self.assertIn('mrr', response.data)
        
        # Check that non-admin users can't access analytics
        self.client.force_authenticate(user=self.user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)