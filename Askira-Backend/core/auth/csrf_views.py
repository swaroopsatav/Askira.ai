"""
CSRF Views for handling CSRF tokens in the API.
"""
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.middleware.csrf import get_token


@api_view(['GET'])
@permission_classes([AllowAny])
@authentication_classes([])
def get_csrf_token(request, *args, **kwargs):
    """
    View to get a CSRF token.
    This is needed for frontend applications to make POST requests.
    """
    # Get the CSRF token
    csrf_token = get_token(request)
    
    # Create response with the token in the body
    response = Response(
        {
            'detail': 'CSRF cookie set',
            'csrfToken': csrf_token
        },
        status=status.HTTP_200_OK
    )
    
    # Also set it in the cookie for traditional form submissions
    response.set_cookie(
        'csrftoken',
        csrf_token,
        max_age=60 * 60 * 24,  # 1 day
        httponly=False,  # Allow JavaScript to read the cookie
        samesite='Lax',  # Can be 'Lax' or 'None' if you need cross-site requests
        secure=request.is_secure(),
        path='/',  # Make sure the cookie is available on all paths
    )
    
    # Add CORS headers if needed
    response['Access-Control-Allow-Credentials'] = 'true'
    response['Access-Control-Allow-Origin'] = request.headers.get('Origin', '*')
    response['Access-Control-Allow-Headers'] = 'Content-Type, X-CSRFToken, X-Requested-With'
    
    return response
