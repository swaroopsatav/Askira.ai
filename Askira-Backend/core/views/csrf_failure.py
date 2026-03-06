"""
Custom CSRF failure view to return JSON responses for API requests.
"""
import logging
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.middleware.csrf import get_token
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

logger = logging.getLogger(__name__)

def csrf_failure(request, reason=""):
    """
    Custom view function to handle CSRF verification failures.
    
    Args:
        request: The request object
        reason: The reason for the CSRF failure
        
    Returns:
        JsonResponse: A JSON response with the error details
    """
    # Log the CSRF failure for debugging
    logger.warning(
        'CSRF verification failed: %s - %s',
        reason,
        request.path,
        extra={
            'user': str(request.user) if hasattr(request, 'user') else 'AnonymousUser',
            'method': request.method,
            'path': request.path,
            'content_type': request.content_type,
            'meta': {k: str(v) for k, v in request.META.items() if k.startswith('HTTP_')},
        }
    )
    
    # Return a JSON response for API requests
    if request.path.startswith('/api/') or 'application/json' in request.META.get('HTTP_ACCEPT', ''):
        return JsonResponse(
            {
                'success': False,
                'error': 'CSRF verification failed',
                'detail': str(reason) or 'CSRF token missing or incorrect',
                'code': 'csrf_failure',
            },
            status=status.HTTP_403_FORBIDDEN,
            headers={
                'X-CSRFToken': request.META.get('CSRF_COOKIE', ''),
                'Access-Control-Allow-Origin': request.META.get('HTTP_ORIGIN', '*'),
                'Access-Control-Allow-Credentials': 'true',
            }
        )
    
    # Fall back to the default CSRF failure view for non-API requests
    from django.views.csrf import csrf_failure as default_csrf_failure
    return default_csrf_failure(request, reason=reason)


@api_view(['GET'])
@permission_classes([AllowAny])
@ensure_csrf_cookie
def get_csrf_token(request,*args,**kwargs):
    """
    View to get a CSRF token.
    This sets the CSRF token in a cookie and returns it in the response.
    """
    # Get the CSRF token
    csrf_token = get_token(request)
    
    # Return the token in the response
    response = JsonResponse({
        'success': True,
        'csrftoken': csrf_token,
    })
    
    # Set the CSRF token in a cookie
    response.set_cookie(
        'csrftoken',
        csrf_token,
        max_age=60 * 60 * 24 * 7,  # 1 week
        httponly=False,  # Allow JavaScript to read the cookie
        samesite='Lax',
        secure=request.is_secure(),
    )
    
    return response
