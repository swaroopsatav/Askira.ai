from rest_framework.throttling import UserRateThrottle


class AdminRateThrottle(UserRateThrottle):
    """
    Throttle for admin operations.
    Less restrictive for authenticated admin users.
    """
    scope = 'admin'

    def allow_request(self, request, view):
        """
        Override to exempt admin users from throttling.
        """
        # Check if user is authenticated and has admin privileges
        if request.user.is_authenticated and (request.user.is_admin() or request.user.is_staff or request.user.is_superuser):
            return True

        # Apply normal throttling for non-admin users 
        return super().allow_request(request, view)
