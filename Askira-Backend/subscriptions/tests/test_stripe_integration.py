"""
Tests for Stripe integration.
"""
import json
from unittest.mock import patch, MagicMock
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from subscriptions.models import Plan, Subscription, Coupon
from subscriptions.services import StripeService

User = get_user_model()

class StripeIntegrationTest(TestCase):
    """
    Test the Stripe integration.
    """
    def setUp(self):
        """
        Set up test data.
        """
        # Create a test user
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword'
        )
        
        # Create a test plan
        self.plan = Plan.objects.create(
            name='Test Plan',
            slug='test-plan',
            stripe_price_id='price_123',
            price=10.00,
            billing_cycle='monthly',
            description='Test plan for testing',
            chat_messages_limit=100
        )
        
        # Create a test coupon
        self.coupon = Coupon.objects.create(
            code='TEST10',
            stripe_coupon_id='coupon_123',
            discount_type='percentage',
            discount_value=10.00,
            is_active=True
        )
        
        # Set up API client
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    @patch('stripe.Customer.create')
    def test_create_customer(self, mock_create):
        """
        Test creating a Stripe customer.
        """
        # Mock the Stripe API response
        mock_customer = MagicMock()
        mock_customer.id = 'cus_123'
        mock_create.return_value = mock_customer
        
        # Call the service method
        customer = StripeService.create_customer(self.user)
        
        # Check that the customer was created
        self.assertEqual(customer.id, 'cus_123')
        
        # Check that the customer ID was stored in the user model
        self.user.refresh_from_db()
        self.assertEqual(self.user.stripe_customer_id, 'cus_123')
        
        # Check that the Stripe API was called with the correct parameters
        mock_create.assert_called_once_with(
            email=self.user.email,
            name=self.user.username,
            metadata={
                'user_id': self.user.id,
                'username': self.user.username
            }
        )

    @patch('stripe.checkout.Session.create')
    def test_create_checkout_session(self, mock_create):
        """
        Test creating a checkout session.
        """
        # Mock the Stripe API response
        mock_session = MagicMock()
        mock_session.id = 'cs_123'
        mock_session.url = 'https://checkout.stripe.com/cs_123'
        mock_create.return_value = mock_session
        
        # Set up request data
        data = {
            'plan_id': self.plan.id,
            'coupon_code': self.coupon.code,
            'success_url': 'https://example.com/success',
            'cancel_url': 'https://example.com/cancel'
        }
        
        # Make the request
        response = self.client.post(reverse('checkout-session'), data, format='json')
        
        # Check the response
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['session_id'], 'cs_123')
        self.assertEqual(response.data['checkout_url'], 'https://checkout.stripe.com/cs_123')

    @patch('subscriptions.services.StripeService.handle_webhook_event')
    def test_webhook_checkout_session_completed(self, mock_handle_event):
        """
        Test handling a checkout.session.completed webhook event.
        """
        # Mock the webhook event
        event = MagicMock()
        event.type = 'checkout.session.completed'
        event.data.object = {
            'id': 'cs_123',
            'subscription': 'sub_123',
            'metadata': {
                'user_id': str(self.user.id),
                'plan_id': str(self.plan.id),
                'coupon_id': str(self.coupon.id)
            }
        }
        mock_handle_event.return_value = event
        
        # Set up the client
        client = Client()
        
        # Make the request
        response = client.post(
            reverse('stripe-webhook'),
            data=json.dumps({'type': 'checkout.session.completed'}),
            content_type='application/json',
            HTTP_STRIPE_SIGNATURE='sig_123'
        )
        
        # Check the response
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Check that a subscription was created
        self.assertTrue(Subscription.objects.filter(
            user=self.user,
            plan=self.plan,
            stripe_subscription_id='sub_123'
        ).exists())

    @patch('stripe.PaymentMethod.create')
    @patch('stripe.PaymentMethod.attach')
    @patch('stripe.Customer.modify')
    def test_add_payment_method(self, mock_modify, mock_attach, mock_create):
        """
        Test adding a payment method.
        """
        # Mock the Stripe API responses
        mock_payment_method = MagicMock()
        mock_payment_method.id = 'pm_123'
        mock_payment_method.card.brand = 'visa'
        mock_payment_method.card.last4 = '4242'
        mock_payment_method.card.exp_month = 12
        mock_payment_method.card.exp_year = 2025
        mock_payment_method.billing_details = MagicMock()
        mock_payment_method.billing_details.to_dict.return_value = {}
        mock_create.return_value = mock_payment_method
        
        # Set the user's Stripe customer ID
        self.user.stripe_customer_id = 'cus_123'
        self.user.save()
        
        # Set up request data
        data = {
            'card_number': '4242424242424242',
            'expiry_month': '12',
            'expiry_year': '2025',
            'cvc': '123',
            'name_on_card': 'Test User'
        }
        
        # Make the request
        response = self.client.post(reverse('payment-methods-list'), data, format='json')
        
        # Check the response
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Check that the payment method was created
        self.assertEqual(response.data['stripe_payment_method_id'], 'pm_123')
        self.assertEqual(response.data['brand'], 'visa')
        self.assertEqual(response.data['last4'], '4242')
        
        # Check that the Stripe API was called with the correct parameters
        mock_create.assert_called_once_with(
            type='card',
            card={
                'number': '4242424242424242',
                'exp_month': 12,
                'exp_year': 2025,
                'cvc': '123',
            },
            billing_details={
                'name': 'Test User',
                'address': None
            }
        )
        
        mock_attach.assert_called_once_with(
            'pm_123',
            customer='cus_123'
        )
        
        mock_modify.assert_called_once_with(
            'cus_123',
            invoice_settings={
                'default_payment_method': 'pm_123'
            }
        )