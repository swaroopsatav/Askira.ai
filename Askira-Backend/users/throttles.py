from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
from django.core.cache import cache
import hashlib
import time
import logging

# Set up logging
logger = logging.getLogger(__name__)


class AuthRateThrottle(AnonRateThrottle):
    """
    Throttle for authentication endpoints (login, register, password reset)
    """
    scope = 'auth'
    rate = '100/day'


class LoginAttemptThrottle(AnonRateThrottle):
    """
    Specialized throttle for login attempts.

    This throttle is more restrictive than the general auth throttle and is
    specifically designed to prevent brute force attacks on login endpoints.

    It implements progressive rate limiting:
    - After 3 failed attempts, rate is limited to 1 per minute
    - After 5 failed attempts, rate is limited to 1 per 5 minutes
    - After 10 failed attempts, rate is limited to 1 per hour

    Failed attempts are tracked per username and IP address combination.
    """
    scope = 'login'
    rate = '10/min'

    def get_cache_key(self, request, view):
        """
        Generate a cache key based on the username and client's IP address.
        This ensures that rate limiting is applied per username and IP combination.
        """
        # Get the client's IP address
        ip = self.get_client_ip(request)

        if not ip:
            return None

        # Get the username from the request data
        username = request.data.get('username', '') if hasattr(request, 'data') else ''

        # Create a unique key for this username and IP
        view_name = view.__class__.__name__

        # Hash the IP address and username for privacy
        hashed_ip = hashlib.md5(ip.encode()).hexdigest()
        hashed_username = hashlib.md5(username.encode()).hexdigest() if username else 'anonymous'

        return f"login_attempt_{view_name}_{hashed_username}_{hashed_ip}"

    def get_client_ip(self, request):
        """
        Get the client's IP address from the request.
        Handles cases where the request is behind a proxy.
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            # Get the first IP in the chain (client IP)
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '')
        return ip

    def allow_request(self, request, view):
        """
        Implement progressive rate limiting based on failed login attempts.
        """
        # Only apply to login views 
        if not hasattr(view, 'basename') or view.basename != 'login':
            return True

        # Get the cache key for this username and IP
        key = self.get_cache_key(request, view)

        if not key:
            return False

        # Get the current count of failed attempts
        failed_attempts_key = f"{key}_failed_attempts"
        failed_attempts = cache.get(failed_attempts_key, 0)

        # Determine the rate limit based on the number of failed attempts
        if failed_attempts >= 10:
            # After 10 failed attempts, limit to 1 request per hour
            self.rate = '1/hour'
            # Log the severe rate limiting
            logger.warning(f"Severe rate limiting applied after 10 failed login attempts: {key}")
        elif failed_attempts >= 5:
            # After 5 failed attempts, limit to 1 request per 5 minutes
            self.rate = '1/5min'
            # Log the increased rate limiting
            logger.info(f"Increased rate limiting applied after 5 failed login attempts: {key}")
        elif failed_attempts >= 3:
            # After 3 failed attempts, limit to 1 request per minute
            self.rate = '1/min'

        # Apply the standard throttling logic with the adjusted rate
        return super().allow_request(request, view)

    def increment_failed_attempts(self, request, view):
        """
        Increment the count of failed login attempts.
        This should be called when a login attempt fails.
        """
        key = self.get_cache_key(request, view)
        if not key:
            return 0

        failed_attempts_key = f"{key}_failed_attempts"

        # Get the current count and increment it
        failed_attempts = cache.get(failed_attempts_key, 0)
        failed_attempts += 1

        # Store the updated count with a 24-hour expiration
        cache.set(failed_attempts_key, failed_attempts, 86400)  # 24 hours in seconds

        # Log the failed attempt
        if failed_attempts >= 3:
            logger.warning(f"Failed login attempt {failed_attempts} for {key}")

        return failed_attempts

    def reset_failed_attempts(self, request, view):
        """
        Reset the count of failed login attempts.
        This should be called when a login attempt succeeds.
        """
        key = self.get_cache_key(request, view)
        if not key:
            return

        failed_attempts_key = f"{key}_failed_attempts"

        # Reset the count
        cache.delete(failed_attempts_key)

        # Log the reset
        logger.info(f"Reset failed login attempts for {key} after successful login")


class SensitiveOperationRateThrottle(UserRateThrottle):
    """
    Throttle for sensitive operations (password change, email change, etc.)
    """
    scope = 'sensitive'
    rate = '10/min'


class IPBasedRateThrottle(AnonRateThrottle):
    """
    Implements IP-based rate limiting for sensitive operations.
    This is more restrictive than the standard throttles and is intended
    to prevent brute force attacks on sensitive endpoints.
    """
    scope = 'ip'
    rate = '1000/day'

    def get_cache_key(self, request, view):
        """
        Generate a cache key based on the client's IP address.
        This ensures that rate limiting is applied per IP address.
        """
        # Get the client's IP address
        ip = self.get_client_ip(request)
        if not ip:
            return None

        # Create a unique key for this IP and view
        view_name = view.__class__.__name__

        # Hash the IP address for privacy
        hashed_ip = hashlib.md5(ip.encode()).hexdigest()

        return f"ip_throttle_{view_name}_{hashed_ip}"

    def get_client_ip(self, request):
        """
        Get the client's IP address from the request.
        Handles cases where the request is behind a proxy.
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            # Get the first IP in the chain (client IP)
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '')
        return ip


class AdminRateThrottle(UserRateThrottle):
    """
    Throttle for admin operations.
    Less restrictive for authenticated admin users.
    """
    scope = 'admin'
    rate = '1000/hour'

    def allow_request(self, request, view):
        """
        Override to exempt admin users from throttling.
        """
        # Check if user is authenticated and has admin privileges
        if request.user and request.user.is_authenticated and (request.user.is_admin() or request.user.is_staff or request.user.is_superuser):
            return True

        # Apply normal throttling for non-admin users
        return super().allow_request(request, view)


class FailedLoginThrottle(AnonRateThrottle):
    """
    Specialized throttle specifically for failed login attempts.

    This throttle is more restrictive than the general login throttle and is
    specifically designed to prevent brute force attacks by limiting the rate
    of failed login attempts.

    It uses a separate scope from the regular login throttle, allowing for
    different rate limits for failed attempts vs. all login attempts.
    """
    scope = 'failed_login'
    rate = '3/minute'

    def get_cache_key(self, request, view):
        """
        Generate a cache key based on the username and client's IP address.
        This ensures that rate limiting is applied per username and IP combination.
        """
        # Get the client's IP address
        ip = self.get_client_ip(request)

        if not ip:
            return None

        # Get the username from the request data
        username = request.data.get('username', '') if hasattr(request, 'data') else ''

        # Create a unique key for this username and IP
        view_name = view.__class__.__name__

        # Hash the IP address and username for privacy
        hashed_ip = hashlib.md5(ip.encode()).hexdigest()
        hashed_username = hashlib.md5(username.encode()).hexdigest() if username else 'anonymous'

        return f"failed_login_{view_name}_{hashed_username}_{hashed_ip}"

    def get_client_ip(self, request):
        """
        Get the client's IP address from the request.
        Handles cases where the request is behind a proxy.
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            # Get the first IP in the chain (client IP)
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '')
        return ip
