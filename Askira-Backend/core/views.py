 from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_http_methods
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_exempt
from django.middleware.csrf import get_token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

@require_GET
def index(request):
    return render(request, 'index.html')

@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """Health check endpoint for load balancers and monitoring"""
    return Response({'status': 'ok'}, status=status.HTTP_200_OK)

@api_view(['GET'])
@permission_classes([AllowAny])
@ensure_csrf_cookie
def get_csrf_token(request, *args, **kwargs):
    """
    View to get CSRF token for the frontend
    """
    response = Response({'message': 'CSRF cookie set'})
    response['X-CSRFToken'] = get_token(request)
    return response

def csrf_failure(request, reason=""):
    """
    Custom CSRF failure view that returns a JSON response
    """
    return JsonResponse(
        {'error': 'CSRF verification failed', 'detail': str(reason)},
        status=403
    )
