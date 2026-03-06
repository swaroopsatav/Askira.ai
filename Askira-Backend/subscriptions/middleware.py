"""
Middleware for subscription validation.
"""

from django.utils import timezone
from django.urls import resolve
from django.http import JsonResponse
import logging
from django.utils.deprecation import MiddlewareMixin
from .models import Subscription

logger = logging.getLogger(__name__)

class SubscriptionMiddleware:
    """
    Middleware to check if a user has an active subscription for certain endpoints.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        
    def __call__(self, request):
        # Process request before view is called
        if not self._should_check_subscription(request):
            return self.get_response(request)
        
        # Check if user has an active subscription
        user = request.user
        if not user.is_authenticated:
            return self.get_response(request)
        
        # Get the current active subscription
        try:
            subscription = Subscription.objects.filter(
                user=user,
                status='active',
                end_date__gt=timezone.now()
            ).first()
            
            # If no active subscription, check if user is on a free plan
            if not subscription:
                # Allow access to free endpoints
                if self._is_free_endpoint(request):
                    return self.get_response(request)
                
                # Check if user has reached chat limit
                if self._is_chat_endpoint(request) and user.has_reached_chat_limit():
                    return JsonResponse({
                        'error': 'You have reached your chat limit. Please upgrade your subscription to continue.',
                        'code': 'subscription_limit_reached'
                    }, status=402)  # 402 Payment Required
            
            # If subscription exists, check if user has reached chat limit
            elif self._is_chat_endpoint(request) and subscription.has_reached_chat_limit():
                return JsonResponse({
                    'error': 'You have reached your chat limit for this billing period. Please upgrade your subscription to continue.',
                    'code': 'subscription_limit_reached'
                }, status=402)  # 402 Payment Required
            
            # Track chat usage if it's a chat endpoint
            if self._is_chat_endpoint(request) and request.method == 'POST':
                if subscription:
                    subscription.increment_chat_usage()
                else:
                    user.increment_chat_usage()
        
        except Exception as e:
            logger.error(f"Error checking subscription: {str(e)}")
        
        # Continue processing the request
        return self.get_response(request)
    
    def _should_check_subscription(self, request):
        """
        Determine if subscription should be checked for this request.
        """
        # Skip subscription check for authentication endpoints
        if request.path.startswith('/api/v1/users/login') or \
           request.path.startswith('/api/v1/users/register') or \
           request.path.startswith('/api/v1/users/token') or \
           request.path.startswith('/api/v1/subscriptions') or \
           request.path.startswith('/api/v1/users/password-reset') or \
           request.path.startswith('/api/v1/users/verify-email'):
            return False
        
        # Skip for admin endpoints
        if request.path.startswith('/api/v1/admin-api'):
            return False
        
        # Skip for documentation endpoints
        if request.path.startswith('/api/schema') or \
           request.path.startswith('/api/docs') or \
           request.path.startswith('/api/redoc'):
            return False
        
        # Check subscription for chat endpoints
        if self._is_chat_endpoint(request):
            return True
        
        return False
    
    def _is_chat_endpoint(self, request):
        """
        Check if the request is for a chat endpoint.
        """
        return request.path.startswith('/api/v1/chat') or \
               request.path.startswith('/api/v1/gemini/chat')
    
    def _is_free_endpoint(self, request):
        """
        Check if the endpoint is available on the free plan.
        """
        # Define endpoints that are available on the free plan
        free_endpoints = [
            '/api/v1/users/profile',
            '/api/v1/users/me',
        ]
        
        # Check if the path starts with any of the free endpoints
        for endpoint in free_endpoints:
            if request.path.startswith(endpoint):
                return True
        
        return False

class SubscriptionValidationMiddleware(MiddlewareMixin):
    def process_request(self, request):
        user = getattr(request, 'user', None)
        if user and user.is_authenticated:
            has_active = Subscription.objects.filter(user=user, status='active').exists()
            request.has_active_subscription = has_active
        else:
            request.has_active_subscription = False