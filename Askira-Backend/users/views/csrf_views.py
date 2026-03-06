"""
CSRF token view for frontend to retrieve CSRF token.
"""
from django.http import JsonResponse
from django.views import View
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie
from django.utils.decorators import method_decorator
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

@method_decorator(ensure_csrf_cookie, name='dispatch')
class GetCSRFTokenView(View):
    """
    View to get CSRF token for the frontend.
    This is needed when the frontend is on a different domain or port.
    """
    def get(self, request, *args, **kwargs):
        """
        Return the CSRF token in a JSON response.
        
        This endpoint is safe to be cached by browsers since the CSRF token
        is tied to the session and will be regenerated if needed.
        """
        try:
            # Get the CSRF token (this will set the cookie if not already set)
            csrf_token = get_token(request)
            
            if not csrf_token:
                logger.warning('Failed to generate CSRF token')
                return JsonResponse(
                    {'success': False, 'error': 'Failed to generate CSRF token'},
                    status=500
                )
            
            response = JsonResponse({
                'success': True,
                'csrfToken': csrf_token,
                'message': 'CSRF token generated successfully'
            })
            
            # Set CORS headers
            origin = request.META.get('HTTP_ORIGIN', '')
            allowed_origins = [
                'http://localhost:5173',
                'http://127.0.0.1:5173',
                'http://localhost:3000',
                'http://127.0.0.1:3000',
            ]
            
            if origin in allowed_origins:
                response['Access-Control-Allow-Origin'] = origin
                response['Access-Control-Allow-Credentials'] = 'true'
                response['Access-Control-Allow-Headers'] = 'Content-Type, X-CSRFToken, X-Requested-With'
                response['Access-Control-Allow-Methods'] = 'GET, POST, PUT, PATCH, DELETE, OPTIONS'
                response['Access-Control-Expose-Headers'] = 'Content-Type, X-CSRFToken'
            
            # Cache control headers
            response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            response['Pragma'] = 'no-cache'
            response['Expires'] = '0'
            
            # Security headers
            response['X-Content-Type-Options'] = 'nosniff'
            response['X-Frame-Options'] = 'DENY'
            response['X-XSS-Protection'] = '1; mode=block'
            
            # Set the CSRF cookie with secure flags in production
            response.set_cookie(
                'csrftoken',
                csrf_token,
                max_age=60 * 60 * 24 * 7,  # 1 week
                httponly=False,  # Allow JavaScript to read the cookie
                samesite='Lax',
                secure=not settings.DEBUG,  # Only secure in production
                path='/',
            )
            
            return response
            
        except Exception as e:
            logger.error(f'Error generating CSRF token: {str(e)}', exc_info=True)
            return JsonResponse(
                {'success': False, 'error': 'Internal server error'},
                status=500
            )
    
    def options(self, request, *args, **kwargs):
        """Handle CORS preflight requests."""
        response = JsonResponse({'success': True})
        
        # Set CORS headers for preflight
        origin = request.META.get('HTTP_ORIGIN', '')
        allowed_origins = [
            'http://localhost:5173',
            'http://127.0.0.1:5173',
            'http://localhost:3000',
            'http://127.0.0.1:3000',
        ]
        
        if origin in allowed_origins:
            response['Access-Control-Allow-Origin'] = origin
            response['Access-Control-Allow-Credentials'] = 'true'
            response['Access-Control-Allow-Headers'] = 'Content-Type, X-CSRFToken, X-Requested-With'
            response['Access-Control-Allow-Methods'] = 'GET, POST, PUT, PATCH, DELETE, OPTIONS'
            response['Access-Control-Max-Age'] = '86400'  # 24 hours
        
        return response
