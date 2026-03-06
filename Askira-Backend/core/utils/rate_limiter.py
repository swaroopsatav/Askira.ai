"""
Rate limiting utilities for API endpoints.
"""
from functools import wraps
from django.core.cache import cache
from django.http import JsonResponse
from django.conf import settings
from rest_framework import status
import time

def rate_limited(key_prefix: str, rate: str = '5/m', block: bool = True):
    """
    Rate limit decorator for API views.
    
    Args:
        key_prefix (str): Prefix for the cache key
        rate (str): Rate limit string (e.g., '5/m' for 5 requests per minute)
        block (bool): Whether to block requests that exceed the rate limit
        
    Returns:
        function: Decorated view function
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            # Parse rate string (e.g., '5/m' -> 5 requests per 60 seconds)
            num_requests, period = rate.split('/')
            num_requests = int(num_requests)
            period_seconds = 60 if period == 'm' else 1  # Only supporting per-minute for now
            
            # Create a unique key for this user and endpoint
            ip = request.META.get('REMOTE_ADDR', '')
            user_id = str(request.user.id) if request.user.is_authenticated else 'anonymous'
            cache_key = f'rl:{key_prefix}:{user_id}:{ip}'
            
            # Get current request count and last reset time
            current = cache.get(cache_key, {'count': 0, 'reset_time': time.time() + period_seconds})
            
            # Reset counter if period has passed
            if time.time() > current['reset_time']:
                current = {'count': 0, 'reset_time': time.time() + period_seconds}
            
            # Check rate limit
            if current['count'] >= num_requests:
                if block:
                    return JsonResponse(
                        {
                            'error': 'Rate limit exceeded',
                            'retry_after': int(current['reset_time'] - time.time())
                        },
                        status=status.HTTP_429_TOO_MANY_REQUESTS
                    )
            
            # Increment counter
            current['count'] += 1
            cache.set(cache_key, current, timeout=int(current['reset_time'] - time.time()))
            
            # Add rate limit headers
            response = view_func(request, *args, **kwargs)
            if not hasattr(response, '_closable_objects'):
                response = JsonResponse(response) if not isinstance(response, JsonResponse) else response
            
            response['X-RateLimit-Limit'] = num_requests
            response['X-RateLimit-Remaining'] = max(0, num_requests - current['count'])
            response['X-RateLimit-Reset'] = int(current['reset_time'])
            
            return response
            
        return _wrapped_view
    return decorator
