"""
Caching utilities for the Askira project.
"""
from django.core.cache import cache
from django.conf import settings
from functools import wraps
import hashlib
import json
import logging
from rest_framework.response import Response

logger = logging.getLogger(__name__)

def get_cache_key(prefix, *args, **kwargs):
    """
    Generate a cache key based on the prefix and arguments.
    
    Args:
        prefix (str): A prefix for the cache key
        *args: Positional arguments to include in the key
        **kwargs: Keyword arguments to include in the key
        
    Returns:
        str: A unique cache key
    """
    # Sort kwargs to ensure consistent key generation
    kwargs_str = json.dumps(kwargs, sort_keys=True) if kwargs else ''
    args_str = json.dumps(args) if args else ''
    
    # Create a hash of the arguments
    key_hash = hashlib.md5(f"{args_str}:{kwargs_str}".encode()).hexdigest()
    
    return f"{prefix}:{key_hash}"

def cache_response(timeout=None, key_prefix=None):
    """
    Decorator to cache API responses.
    
    Args:
        timeout (int, optional): Cache timeout in seconds. Defaults to settings.CACHE_TTL['default'].
        key_prefix (str, optional): Prefix for the cache key. Defaults to the function name.
        
    Returns:
        function: Decorated function
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(self, request, *args, **kwargs):
            # Skip caching for non-GET requests
            if request.method != 'GET':
                return view_func(self, request, *args, **kwargs)
                
            # Skip caching for authenticated users with specific roles
            if hasattr(request, 'user') and request.user.is_authenticated:
                if hasattr(request.user, 'role') and request.user.role in ['admin']:
                    return view_func(self, request, *args, **kwargs)
            
            # Generate cache key
            prefix = key_prefix or f"view:{view_func.__module__}.{view_func.__name__}"
            
            # Include query parameters in the cache key
            query_params = dict(request.query_params.items())
            
            cache_key = get_cache_key(prefix, path=request.path, query_params=query_params)
            
            # Get timeout from settings if not provided
            cache_timeout = timeout
            if cache_timeout is None:
                cache_timeout = settings.CACHE_TTL.get('api_response', 300)  # Default 5 minutes
                
            # Try to get from cache
            cached_data = cache.get(cache_key)
            if cached_data is not None:
                logger.debug(f"Cache hit for {cache_key}")
                return Response(cached_data)
                
            # Generate the response
            response = view_func(self, request, *args, **kwargs)

            # If the response is a DRF Response, cache its .data
            if isinstance(response, Response):
                cache.set(cache_key, response.data, cache_timeout)
            else:
                cache.set(cache_key, response, cache_timeout)
            logger.debug(f"Cached response for {cache_key} with timeout {cache_timeout}s")
            
            return response
        return _wrapped_view
    return decorator

def invalidate_cache(prefix, *args, **kwargs):
    """
    Invalidate a specific cache entry.
    
    Args:
        prefix (str): The prefix used when caching
        *args: Positional arguments used in the cache key
        **kwargs: Keyword arguments used in the cache key
    """
    cache_key = get_cache_key(prefix, *args, **kwargs)
    cache.delete(cache_key)
    logger.debug(f"Invalidated cache for {cache_key}")

def invalidate_cache_pattern(pattern):
    """
    Invalidate all cache entries matching a pattern.
    
    Args:
        pattern (str): Pattern to match cache keys against
    """
    # This requires django-redis as the cache backend
    if hasattr(cache, 'delete_pattern'):
        cache.delete_pattern(pattern)
        logger.debug(f"Invalidated cache pattern {pattern}")
    else:
        logger.warning("Cache backend does not support delete_pattern")

def clear_user_cache(user_id):
    """
    Clear all cache entries related to a specific user.
    
    Args:
        user_id: The ID of the user
    """
    invalidate_cache_pattern(f"*:user:{user_id}:*")
    logger.debug(f"Cleared cache for user {user_id}")

def clear_model_cache(model_name):
    """
    Clear all cache entries related to a specific model.
    
    Args:
        model_name (str): The name of the model
    """
    invalidate_cache_pattern(f"*:{model_name}:*")
    logger.debug(f"Cleared cache for model {model_name}")