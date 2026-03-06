"""
Django development settings for Askira project.

These settings are specific to the development environment.
"""

import os
from .base import *

# SECURITY WARNING: keep the secret key used in production secret!
# For development, we can use a default key if not provided in environment
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY')
if not SECRET_KEY:
    SECRET_KEY = 'django-insecure-dev-only-key-do-not-use-in-production'
    print("WARNING: Using default SECRET_KEY for development. Set DJANGO_SECRET_KEY in environment for production.")

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1', '3.19.150.169']

# Custom management command for HTTPS development
INSTALLED_APPS = list(INSTALLED_APPS) + ['Askira']

# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.path.join(BASE_DIR, 'db.sqlite3'),
    }
}

# Email settings - Using console backend for development
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'

# SMTP Configuration (for reference, not used with console backend)
EMAIL_HOST = os.getenv('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', 587))
EMAIL_USE_TLS = os.getenv('EMAIL_USE_TLS', 'True').lower() == 'true'
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', 'no-reply@gmail.com')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL', 'noreply@example.com')

# Email debug settings
EMAIL_DEBUG = True
LOGGING['loggers']['django.core.mail'] = {
    'level': 'DEBUG',
    'handlers': ['console'],
    'propagate': True,
}

# Print email configuration for debugging
print(f"Email backend: {EMAIL_BACKEND}")
print(f"Default from email: {DEFAULT_FROM_EMAIL}")

# CORS settings for development
CORS_ALLOW_ALL_ORIGINS = False  # Be explicit about allowed origins
CORS_ALLOW_CREDENTIALS = True
CORS_DEBUG = True

# Allowed headers and methods
CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
    'x-csrf-token',
    'xsrf-token',
    'x-xsrf-token',
    'x-http-method-override',
]

CORS_ALLOW_METHODS = [
    'DELETE',
    'GET',
    'OPTIONS',
    'PATCH',
    'POST',
    'PUT',
]

# Explicitly allow the frontend origin
CORS_ALLOWED_ORIGINS = [
    'http://localhost:5173',  # Default Vite dev server
    'http://127.0.0.1:5173',
    'http://localhost:3000',  # Common React dev server
    'http://127.0.0.1:3000',
    'http://localhost:8000',  # Django development server
    'http://127.0.0.1:8000',
    'http://3.19.150.169'
]

# Expose headers to the frontend
CORS_EXPOSE_HEADERS = [
    'Content-Length',
    'X-CSRFToken',
    'X-Requested-With',
    'X-CSRFToken',
    'Content-Type',
    'X-Requested-With',
    'access-control-allow-origin',
    'access-control-allow-credentials',
]

# CSRF settings
CSRF_COOKIE_SAMESITE = 'Lax'  # or 'None' if using HTTPS in development
CSRF_COOKIE_HTTPONLY = False  # Allow JavaScript to read the CSRF token
CSRF_COOKIE_SECURE = False    # Set to True in production with HTTPS
CSRF_USE_SESSIONS = False     # Store CSRF token in cookie, not session
CSRF_COOKIE_NAME = 'csrftoken'
CSRF_HEADER_NAME = 'X-CSRFToken'  # Standard header name for CSRF
CSRF_TRUSTED_ORIGINS = [
    'http://localhost:5173',
    'http://127.0.0.1:5173',
    'http://localhost:3000',
    'http://127.0.0.1:3000',
    'http://localhost:8000',
    'http://127.0.0.1:8000',
    'http://3.19.150.169'
]

# Session settings
SESSION_COOKIE_SAMESITE = 'Lax'
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
SESSION_COOKIE_NAME = 'sessionid'
SESSION_ENGINE = 'django.contrib.sessions.backends.db'  # or 'django.contrib.sessions.backends.cache'
SESSION_COOKIE_AGE = 1209600  # 2 weeks, in seconds

# Don't use CORS_ORIGIN_ALLOW_ALL in favor of explicit CORS_ALLOWED_ORIGINS
CORS_ORIGIN_ALLOW_ALL = False

# Allow credentials to be included in CORS requests
CORS_ALLOW_CREDENTIALS = True

# CORS preflight cache duration (in seconds)
CORS_PREFLIGHT_MAX_AGE = 86400  # 24 hours

# Add CORS middleware to the top of the middleware stack
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
] + [m for m in MIDDLEWARE if m not in ['corsheaders.middleware.CorsMiddleware', 'django.middleware.common.CommonMiddleware']]

# Frontend URL for development
# Using HTTP for local development
FRONTEND_URL = os.environ.get('FRONTEND_URL', 'http://localhost:5173')

# Security settings for development
# CSRF and Session settings for development
CSRF_COOKIE_SECURE = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_HTTPONLY = False  # Allow JavaScript to read the CSRF cookie
CSRF_USE_SESSIONS = False  # Use cookies for CSRF tokens
CSRF_COOKIE_SAMESITE = 'Lax'  # Can be 'Lax' or 'None' if you need cross-site requests
CSRF_HEADER_NAME = 'HTTP_X_CSRFTOKEN'  # The header to look for CSRF token
CSRF_COOKIE_NAME = 'csrftoken'  # Name of the CSRF cookie
CSRF_COOKIE_AGE = 60 * 60 * 24 * 7 * 4  # 4 weeks in seconds
CSRF_COOKIE_PATH = '/'  # The path set on the CSRF cookie
CSRF_FAILURE_VIEW = 'django.views.csrf.csrf_failure'  # Default CSRF failure view

# Trusted origins for CSRF
CSRF_TRUSTED_ORIGINS = [
    'http://localhost:5173',
    'http://127.0.0.1:5173',
    'http://localhost:8000',
    'http://127.0.0.1:8000',
    'http://localhost:3000',
    'http://127.0.0.1:3000',
    'http://3.19.150.169'
]

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
SESSION_COOKIE_AGE = 1209600  # 2 weeks, in seconds
SESSION_SAVE_EVERY_REQUEST = True

# Ensure CORS middleware is properly ordered
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',  # Should be at the top
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',  # After SessionMiddleware
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'allauth.account.middleware.AccountMiddleware',  # Required by django-allauth
    'core.middleware.query_monitoring.QueryMonitoringMiddleware',
    'core.middleware.EnsureCSRFMiddleware',
]
# These are now defined above with the other CSRF settings

# CORS settings
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOWED_ORIGINS = [
    'http://localhost:3000',
    'http://127.0.0.1:3000',
    'http://localhost:8000',
    'http://127.0.0.1:8000',
    'http://localhost:5173',
    'http://127.0.0.1:5173',
    'http://3.19.150.169'
]
CORS_ALLOW_METHODS = [
    'DELETE',
    'GET',
    'OPTIONS',
    'PATCH',
    'POST',
    'PUT',
]
CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
]

# CSRF settings for development
CSRF_TRUSTED_ORIGINS = [
    'http://localhost:5173',
    'http://127.0.0.1:5173',
    'http://localhost:3000',
    'http://127.0.0.1:3000',
    'http://3.19.150.169'
]

# Allow CSRF cookie to be sent with AJAX requests
CSRF_COOKIE_HTTPONLY = False
CSRF_USE_SESSIONS = False
CSRF_COOKIE_SAMESITE = 'Lax'

# Session settings for development
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_AGE = 1209600  # 2 weeks, in seconds
SESSION_SAVE_EVERY_REQUEST = True

# Allow iframe embedding in development
X_FRAME_OPTIONS = 'SAMEORIGIN'

# For development, you might need to disable CSRF checks
# WARNING: Only for development, never in production!
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.BasicAuthentication',
        'dj_rest_auth.jwt_auth.JWTCookieAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',  # For development only
    ],
}

# To enable HTTPS in development, use:
# python manage.py runsslserver --certificate cert.crt --key cert.key

# Content Security Policy settings for development
# More relaxed rules to facilitate development
CSP_DEFAULT_SRC = ("'self'",)
CSP_SCRIPT_SRC = ("'self'", "'unsafe-inline'", "'unsafe-eval'")
CSP_STYLE_SRC = ("'self'", "'unsafe-inline'")
CSP_IMG_SRC = ("'self'", "data:", "http:", "https:")
CSP_FONT_SRC = ("'self'", "data:", "http:", "https:")
CSP_CONNECT_SRC = ("'self'", "ws:", "wss:", "http:", "https:")  # Allow HTTP, HTTPS and WebSockets for development
CSP_FRAME_SRC = ("'self'",)
CSP_REPORT_URI = "/security/csp-report/"
CSP_REPORT_ONLY = True  # Only report violations, don't block content in development

# Permissions Policy for development
PERMISSIONS_POLICY = {
    'accelerometer': '(self)',
    'ambient-light-sensor': '(self)',
    'autoplay': '(self)',
    'camera': '(self)',
    'display-capture': '(self)',
    'document-domain': '(self)',
    'encrypted-media': '(self)',
    'fullscreen': '(self)',
    'geolocation': '(self)',
    'gyroscope': '(self)',
    'magnetometer': '(self)',
    'microphone': '(self)',
    'midi': '(self)',
    'payment': '(self)',
    'picture-in-picture': '(self)',
    'usb': '(self)',
}

# Development encryption settings
# Generate a default encryption key for development if not provided
import secrets
import datetime

if not AES_SECRET_KEY:
    AES_SECRET_KEY = secrets.token_hex(32)
    print("WARNING: Using default AES_SECRET_KEY for development. Set AES_SECRET_KEY in environment for production.")

# Set default last key rotation date if not provided
if not AES_LAST_KEY_ROTATION:
    AES_LAST_KEY_ROTATION = datetime.datetime.now().isoformat()

# Disable throttling for development
REST_FRAMEWORK = {
    **REST_FRAMEWORK,
    'DEFAULT_THROTTLE_CLASSES': [],
    'DEFAULT_THROTTLE_RATES': {},
}

# Stripe API keys (set these in your environment for production)
STRIPE_SECRET_KEY = os.environ.get('STRIPE_SECRET_KEY')
STRIPE_PUBLISHABLE_KEY = os.environ.get('STRIPE_PUBLISHABLE_KEY')
STRIPE_WEBHOOK_SECRET = os.environ.get('STRIPE_WEBHOOK_SECRET')
STRIPE_PRODUCT_ID = os.environ.get('STRIPE_PRODUCT_ID')
STRIPE_API_VERSION = os.environ.get('STRIPE_API_VERSION', '2025-05-28.basil')
STRIPE_CURRENCY = os.environ.get('STRIPE_CURRENCY', 'USD')