"""
CSRF middleware to ensure the CSRF cookie is set on every response.
"""
import logging
from django.middleware.csrf import get_token
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)

class EnsureCSRFMiddleware(MiddlewareMixin):
    """
    Middleware to ensure the CSRF cookie is set on every response.
    
    This is necessary for SPAs that might make their first request to an API endpoint
    that doesn't use CSRF protection, but then need the CSRF token for subsequent requests.
    """
    def process_response(self, request, response):
        # Only set CSRF cookie if the response is successful and doesn't already have it
        if 200 <= response.status_code < 300 and 'Set-Cookie' not in response:
            # Get the CSRF token (this will set the cookie if not already set)
            csrf_token = get_token(request)
            
            # Set the cookie with appropriate attributes
            if hasattr(request, 'csrf_cookie_needed') and request.csrf_cookie_needed:
                response.set_cookie(
                    'csrftoken',
                    csrf_token,
                    max_age=60 * 60 * 24 * 7,  # 1 week
                    httponly=False,  # Allow JavaScript to read the cookie
                    samesite='Lax',
                    secure=getattr(request, 'is_secure', False),
                    path='/',
                )
                logger.debug('Set CSRF cookie in EnsureCSRFMiddleware')
        
        return response
