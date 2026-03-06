"""
Authentication token utilities.

This module provides functions for working with authentication tokens,
including caching and session management.
"""

import functools
import hashlib
import json
from django.core.cache import cache

def cached(timeout=300, key_prefix=''):
    """
    Decorator for caching function results.

    This decorator caches the result of a function call for a specified time period.
    It creates a cache key based on the function name, arguments, and an optional prefix.

    Args:
        timeout (int): Time in seconds to cache the result (default: 300 seconds / 5 minutes)
        key_prefix (str): Optional prefix for the cache key

    Returns:
        The decorated function

    Example:
        @cached(timeout=3600, key_prefix='user_profile')
        def get_user_profile(user_id):
            # Expensive database query
            return User.objects.get(id=user_id)
    """

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Create a cache key based on function name, args, kwargs
            key_parts = [key_prefix, func.__module__, func.__name__]

            # Add args and kwargs to key
            if args:
                key_parts.append(str(args))
            if kwargs:
                # Sort kwargs by key to ensure consistent ordering
                key_parts.append(str(sorted(kwargs.items())))

            # Create a hash of the key parts
            key = hashlib.md5(json.dumps(key_parts).encode()).hexdigest()

            # Check if result is in cache
            cached_result = cache.get(key)
            if cached_result is not None:
                return cached_result

            # Call the function and cache the result
            result = func(*args, **kwargs)
            cache.set(key, result, timeout)
            return result

        return wrapper

    return decorator


def invalidate_cache(key_prefix):
    """
    Utility function to invalidate cache entries with a specific prefix.

    This is useful for cache invalidation when data changes. Note that this
    is a simple implementation and may not work with all cache backends.
    For more complex invalidation, consider using cache versioning or tags.

    Args:
        key_prefix (str): The prefix of cache keys to invalidate
    """
    # For most cache backends, we can't easily find all keys with a prefix
    # This is a simple implementation that works with the default cache
    if hasattr(cache, 'delete_pattern'):
        # Some cache backends support pattern-based deletion
        cache.delete_pattern(f"{key_prefix}*")
    else:
        # For other backends, we can only delete specific keys
        # In a real implementation, you might want to keep track of keys
        # or use a more sophisticated caching solution
        pass