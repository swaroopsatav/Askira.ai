from django.test import TestCase, RequestFactory
from django.core.cache import cache
from django.contrib.auth import get_user_model
from rest_framework.views import APIView
from rest_framework.response import Response
from core.utils.cache import (
    get_cache_key,
    cache_response,
    invalidate_cache,
    invalidate_cache_pattern,
    clear_user_cache,
    clear_model_cache,
)
import json

User = get_user_model()

class CacheUtilsTestCase(TestCase):
    """Test cases for cache utilities."""

    def setUp(self):
        self.factory = RequestFactory()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.admin_user = User.objects.create_user(
            username='adminuser',
            email='admin@example.com',
            password='adminpass123',
            is_staff=True,
            is_superuser=True
        )
        # Set admin role if the User model has this field
        if hasattr(self.admin_user, 'role'):
            self.admin_user.role = 'admin'
            self.admin_user.save()

        # Clear cache before tests
        cache.clear()

    def tearDown(self):
        # Clear cache after tests
        cache.clear()

    def test_get_cache_key(self):
        """Test that get_cache_key generates consistent keys."""
        # Test with simple args
        key1 = get_cache_key('test', 1, 2, 3)
        key2 = get_cache_key('test', 1, 2, 3)
        self.assertEqual(key1, key2)

        # Test with kwargs
        key3 = get_cache_key('test', a=1, b=2)
        key4 = get_cache_key('test', b=2, a=1)  # Different order, same result
        self.assertEqual(key3, key4)

        # Test with mixed args and kwargs
        key5 = get_cache_key('test', 1, 2, a=3, b=4)
        key6 = get_cache_key('test', 1, 2, b=4, a=3)  # Different order, same result
        self.assertEqual(key5, key6)

        # Test with different values
        key7 = get_cache_key('test', 1, 2, 3)
        key8 = get_cache_key('test', 1, 2, 4)  # Different arg
        self.assertNotEqual(key7, key8)

    def test_cache_response_decorator(self):
        """Test that cache_response decorator caches API responses."""
        # Define a test view with the cache_response decorator
        class TestView(APIView):
            @cache_response(timeout=60, key_prefix='test_view')
            def get(self, request, *args, **kwargs):
                # This should only be called once if caching works
                return Response({'data': 'test_data'})

        view = TestView.as_view()
        request = self.factory.get('/test/')
        request.user = self.user
        request.query_params = {}

        # First call should cache the response
        response1 = view(request).render()
        data1 = json.loads(response1.content.decode('utf-8'))

        # Second call should return the cached response
        response2 = view(request).render()
        data2 = json.loads(response2.content.decode('utf-8'))

        # Both responses should be identical
        self.assertEqual(data1, data2)
        self.assertEqual(data1['data'], 'test_data')

    def test_cache_response_with_admin_user(self):
        """Test that cache_response doesn't cache for admin users."""
        # Define a test view with the cache_response decorator
        class TestView(APIView):
            counter = 0

            @cache_response(timeout=60, key_prefix='test_view')
            def get(self, request, *args, **kwargs):
                # Increment counter to track calls
                TestView.counter += 1
                return Response({'data': 'test_data', 'counter': TestView.counter})

        view = TestView.as_view()
        request = self.factory.get('/test/')
        request.user = self.admin_user
        request.query_params = {}

        # First call
        response1 = view(request).render()
        data1 = json.loads(response1.content.decode('utf-8'))

        # Second call should not use cache for admin user
        response2 = view(request).render()
        data2 = json.loads(response2.content.decode('utf-8'))

        # Counter should be incremented for both calls
        self.assertEqual(data1['counter'], 1)
        self.assertEqual(data2['counter'], 2)

    def test_invalidate_cache(self):
        """Test that invalidate_cache removes a specific cache entry."""
        # Set a cache entry
        prefix = 'test_prefix'
        args = (1, 2, 3)
        kwargs = {'a': 1, 'b': 2}
        
        cache_key = get_cache_key(prefix, *args, **kwargs)
        cache.set(cache_key, 'test_value', 300)
        
        # Verify it's in the cache
        self.assertEqual(cache.get(cache_key), 'test_value')
        
        # Invalidate the cache entry
        invalidate_cache(prefix, *args, **kwargs)
        
        # Verify it's no longer in the cache
        self.assertIsNone(cache.get(cache_key))

    def test_clear_user_cache(self):
        """Test that clear_user_cache removes all cache entries for a user."""
        # This test is a bit tricky since delete_pattern is not available in all cache backends
        # We'll mock the invalidate_cache_pattern function
        
        from unittest.mock import patch
        
        with patch('core.utils.cache.invalidate_cache_pattern') as mock_invalidate:
            user_id = 123
            clear_user_cache(user_id)
            
            # Verify invalidate_cache_pattern was called with the correct pattern
            mock_invalidate.assert_called_once_with(f"*:user:{user_id}:*")

    def test_clear_model_cache(self):
        """Test that clear_model_cache removes all cache entries for a model."""
        # Similar to the previous test, we'll mock the invalidate_cache_pattern function
        
        from unittest.mock import patch
        
        with patch('core.utils.cache.invalidate_cache_pattern') as mock_invalidate:
            model_name = 'User'
            clear_model_cache(model_name)
            
            # Verify invalidate_cache_pattern was called with the correct pattern
            mock_invalidate.assert_called_once_with(f"*:{model_name}:*")