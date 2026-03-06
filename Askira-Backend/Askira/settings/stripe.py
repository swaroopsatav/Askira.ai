"""
Stripe settings for the Askira project.
"""

import os
from decouple import config

# Stripe API keys
STRIPE_PUBLISHABLE_KEY = config('STRIPE_PUBLISHABLE_KEY', default=os.environ.get('STRIPE_PUBLISHABLE_KEY'))
STRIPE_SECRET_KEY = config('STRIPE_SECRET_KEY', default=os.environ.get('STRIPE_SECRET_KEY'))
STRIPE_WEBHOOK_SECRET = config('STRIPE_WEBHOOK_SECRET', default=os.environ.get('STRIPE_WEBHOOK_SECRET'))

# Stripe product and price IDs
STRIPE_PRODUCT_ID = config('STRIPE_PRODUCT_ID', default=os.environ.get('STRIPE_PRODUCT_ID'))

# Stripe API version
STRIPE_API_VERSION = config('STRIPE_API_VERSION', default='2025-05-28.basil')

# Stripe webhook endpoint
STRIPE_WEBHOOK_ENDPOINT = '/api/v1/subscriptions/webhook/'

# Default currency
STRIPE_CURRENCY = config('STRIPE_CURRENCY', default='USD')

# Subscription plans
SUBSCRIPTION_PLANS = {
    'free': {
        'name': 'Free',
        'price': 0,
        'chat_messages_limit': 10,
        'features': {
            'basic_chat': True,
            'priority_support': False,
            'advanced_features': False,
        },
    },
    'basic': {
        'name': 'Basic',
        'price': 9.99,
        'chat_messages_limit': 100,
        'features': {
            'basic_chat': True,
            'priority_support': False,
            'advanced_features': False,
        },
    },
    'premium': {
        'name': 'Premium',
        'price': 19.99,
        'chat_messages_limit': 500,
        'is_best_value': True,
        'features': {
            'basic_chat': True,
            'priority_support': True,
            'advanced_features': True,
        },
    },
    'enterprise': {
        'name': 'Enterprise',
        'price': 49.99,
        'chat_messages_limit': 2000,
        'features': {
            'basic_chat': True,
            'priority_support': True,
            'advanced_features': True,
        },
    },
}