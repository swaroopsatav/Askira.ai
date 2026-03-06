from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

@api_view(['GET'])
@permission_classes([AllowAny])
@ensure_csrf_cookie
def get_csrf_token(request):
    """
    View to get a CSRF token. This sets the CSRF cookie in the response
    and returns the token in the response body.
    """
    # Get the CSRF token
    csrf_token = get_token(request)
    
    # Create the response with the token in the body
    response = Response({
        'status': 'success',
        'message': 'CSRF token set in cookie and returned in response',
        'csrf_token': csrf_token
    })
    
    # Set CORS headers to allow the frontend to read the response
    response['Access-Control-Allow-Origin'] = 'http://localhost:5173'  # Or your frontend URL
    response['Access-Control-Allow-Credentials'] = 'true'
    
    # Set the CSRF cookie with appropriate attributes
    response.set_cookie(
        'csrftoken',
        csrf_token,
        max_age=60 * 60 * 24 * 7,  # 1 week
        httponly=False,  # Allow JavaScript to access the cookie
        samesite='Lax',
        secure=request.is_secure(),
        path='/',
    )
    
    return response
