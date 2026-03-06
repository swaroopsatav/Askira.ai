from django.urls import path, include
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_http_methods
import logging
import socket
import os
import sys
import django
from django.db import connections
from django.db.utils import OperationalError
import redis
from .monitoring import metrics_view
from .views import index
from .auth.csrf_views import get_csrf_token as get_csrf_token_view

logger = logging.getLogger(__name__)

def health_check(request):
    """
    Health check endpoint for load balancer.

    Checks:
    1. Database connection
    2. Redis connection
    3. Application status

    Returns:
        HttpResponse: 200 OK if all checks pass, 500 Internal Server Error otherwise
    """
    # Check database connection
    try:
        connections['default'].cursor()
        db_status = "OK"
    except OperationalError:
        db_status = "ERROR"
        return HttpResponse("Database connection failed", status=500)

    # Check Redis connection
    try:
        redis_host = os.environ.get('REDIS_HOST', 'localhost')
        redis_port = int(os.environ.get('REDIS_PORT', 6379))
        redis_client = redis.Redis(host=redis_host, port=redis_port, socket_timeout=5)
        redis_client.ping()
        redis_status = "OK"
    except Exception as e:
        redis_status = f"ERROR: {str(e)}"
        return HttpResponse(f"Redis connection failed: {str(e)}", status=500)

    # Get hostname and IP
    hostname = socket.gethostname()
    try:
        ip = socket.gethostbyname(hostname)
    except:
        ip = "Unknown"

    # Get Django version
    django_version = django.get_version()

    # Get Python version
    python_version = sys.version

    # Prepare response
    response_data = {
        "status": "OK",
        "database": db_status,
        "redis": redis_status,
        "hostname": hostname,
        "ip": ip,
        "django_version": django_version,
        "python_version": python_version,
    }

    # Log health check
    logger.info(f"Health check: {response_data}")

    # Return response
    return HttpResponse(
        f"Status: {response_data['status']}\n"
        f"Database: {response_data['database']}\n"
        f"Redis: {response_data['redis']}\n"
        f"Hostname: {response_data['hostname']}\n"
        f"IP: {response_data['ip']}\n"
        f"Django Version: {response_data['django_version']}\n"
        f"Python Version: {response_data['python_version']}\n",
        content_type="text/plain"
    )

# Core API v1 URLs
core_api_v1_patterns = [
    path('core/csrf/', get_csrf_token_view, name='api-get-csrf'),
    path('core/metrics', metrics_view, name='metrics'),
    # Add other core API v1 endpoints here
]

# Non-versioned URLs
urlpatterns = [
    path('', index, name='index'),
    path('health/', health_check, name='health_check'),
    
    # Versioned API endpoints
    path('', include(core_api_v1_patterns)),
]

