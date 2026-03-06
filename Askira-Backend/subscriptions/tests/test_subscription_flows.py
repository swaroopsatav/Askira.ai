"""
Tests for subscription upgrade/downgrade flows.
"""

import json
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

from subscriptions.models import Plan, Subscription

User = get_user_model()

class SubscriptionFlowsTest(TestCase):
    """
    Test cases for subscription upgrade/downgrade flows.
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
            status='active'
        )
        
        # Set up API client
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
    
    def test_upgrade_subscription(self):
        """
        Test upgrading a subscription to a higher-tier plan.
        """
        # Get the URL for changing the plan
        url = reverse('subscription-detail', args=[self.subscription.id]) + 'change_plan/'
        
        # Prepare data for upgrading to premium plan
        data = {
            'plan_id': self.premium_plan.id,
            'proration_behavior': 'create_prorations'
        }
        
        # Make the request
        response = self.client.post(url, data, format='json')
        
        # Check response
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('Subscription successfully upgraded', response.data['message'])
        
        # Refresh subscription from database
        self.subscription.refresh_from_db()
        
        # Check that the plan was updated
        self.assertEqual(self.subscription.plan.id, self.premium_plan.id)
    
    def test_downgrade_subscription(self):
        """
        Test downgrading a subscription to a lower-tier plan.
        """
        # First, set the subscription to the premium plan
        self.subscription.plan = self.premium_plan
        self.subscription.save()
        
        # Get the URL for changing the plan
        url = reverse('subscription-detail', args=[self.subscription.id]) + 'change_plan/'
        
        # Prepare data for downgrading to basic plan
        data = {
            'plan_id': self.basic_plan.id,
            'proration_behavior': 'create_prorations'
        }
        
        # Make the request
        response = self.client.post(url, data, format='json')
        
        # Check response
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('Subscription successfully downgraded', response.data['message'])
        
        # Refresh subscription from database
        self.subscription.refresh_from_db()
        
        # Check that the plan was updated
        self.assertEqual(self.subscription.plan.id, self.basic_plan.id)