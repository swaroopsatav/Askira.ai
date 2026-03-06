"""
Django production settings for Askira project.

These settings are specific to the production environment.
"""

import os
from .base import *

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY')
if not SECRET_KEY:
    raise ValueError("DJANGO_SECRET_KEY environment variable is not set")

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False

# Allowed hosts should be set from environment variable in production
ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '').split(',')
if not ALLOWED_HOSTS or ALLOWED_HOSTS == ['']:
    raise ValueError("ALLOWED_HOSTS environment variable is not set")

# Database
DATABASES = {
    'default': {
        'ENGINE': os.environ.get('DB_ENGINE', 'django.db.backends.mysql'),
        'NAME': os.environ.get('DB_NAME'),
        'USER': os.environ.get('DB_USER'),
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'HOST': os.environ.get('DB_HOST'),
        'PORT': os.environ.get('DB_PORT', '3306'),
        'CONN_MAX_AGE': 60,
        'CONN_HEALTH_CHECKS': True,
        'OPTIONS': {
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
            'charset': 'utf8mb4',
            'connect_timeout': 10,
        },
        'TEST': {
            'CHARSET': 'utf8mb4',
            'COLLATION': 'utf8mb4_unicode_ci',
        },
    }
}

# Validate database settings
if not all([DATABASES['default']['NAME'], DATABASES['default']['USER'],
            DATABASES['default']['PASSWORD'], DATABASES['default']['HOST']]):
    raise ValueError("Database environment variables are not properly set")

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.environ.get('EMAIL_HOST')
EMAIL_PORT = int(os.environ.get('EMAIL_PORT'))
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD')
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER
if not all([EMAIL_HOST, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD]):
    raise ValueError("Email environment variables are not properly set")

AES_SECRET_KEY = os.environ.get('AES_SECRET_KEY')
if not AES_SECRET_KEY:
    raise ValueError("AES_SECRET_KEY environment variable is not set")

FRONTEND_URL = os.environ.get('FRONTEND_URL')
if not FRONTEND_URL:
    raise ValueError("FRONTEND_URL environment variable is not set")

SITE_NAME = os.environ.get('SITE_NAME', 'Askira')

CORS_ALLOWED_ORIGINS = os.environ.get('CORS_ALLOWED_ORIGINS', '').split(',')
if not CORS_ALLOWED_ORIGINS or CORS_ALLOWED_ORIGINS == ['']:
    raise ValueError("CORS_ALLOWED_ORIGINS environment variable is not set")

CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_METHODS = [
    'GET',
    'POST',
    'PUT',
    'PATCH',
    'DELETE',
    'OPTIONS'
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
CORS_EXPOSE_HEADERS = [
    'content-type',
    'content-length',
]
CORS_PREFLIGHT_MAX_AGE = 86400  # 24 hours

# Security settings for production (HTTPS required)
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SECURE = True
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = 'DENY'
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'

SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_SAMESITE = 'Lax'

SECURE_CROSS_ORIGIN_OPENER_POLICY = 'same-origin'
SECURE_CROSS_ORIGIN_EMBEDDER_POLICY = 'require-corp'
SECURE_CONTENT_TYPE_NOSNIFF = True

# Content Security Policy settings
CSP_DEFAULT_SRC = ("'self'",)
CSP_SCRIPT_SRC = (
    "'self'",
    "https://cdn.jsdelivr.net/",
    "https://cdnjs.cloudflare.com/",
    "'strict-dynamic'",
    "'unsafe-inline'",
)
CSP_STYLE_SRC = (
    "'self'",
    "https://cdn.jsdelivr.net/",
    "https://fonts.googleapis.com/",
    "'unsafe-inline'",
)
CSP_IMG_SRC = (
    "'self'",
    "data:",
    "https://cdn.jsdelivr.net/",
    "https://images.unsplash.com/",
)
CSP_FONT_SRC = (
    "'self'",
    "data:",
    "https://fonts.gstatic.com/",
    "https://cdn.jsdelivr.net/",
)
CSP_CONNECT_SRC = (
    "'self'",
    "https://api.stripe.com/",
)
CSP_FRAME_SRC = ("'self'",)
CSP_FRAME_ANCESTORS = ("'self'",)
CSP_FORM_ACTION = ("'self'",)
CSP_BASE_URI = ("'self'",)
CSP_OBJECT_SRC = ("'none'",)
CSP_MEDIA_SRC = ("'self'",)
CSP_WORKER_SRC = ("'self'",)
CSP_MANIFEST_SRC = ("'self'",)

CSP_REPORT_URI = "/security/csp-report/"
CSP_REPORT_TO = "csp-endpoint"

REPORT_TO_CONFIG = {
    "group": "csp-endpoint",
    "max_age": 10886400,
    "endpoints": [
        {"url": "/security/csp-report/"}
    ]
}
CSP_REPORT_ONLY = False

FEATURE_POLICY = {
    'geolocation': "'self'",
    'microphone': "'none'",
    'camera': "'none'",
    'payment': "'self'",
}

PERMISSIONS_POLICY = {
    'accelerometer': '()',
    'ambient-light-sensor': '()',
    'autoplay': '(self)',
    'camera': '()',
    'display-capture': '()',
    'document-domain': '()',
    'encrypted-media': '(self)',
    'fullscreen': '(self)',
    'geolocation': '()',
    'gyroscope': '()',
    'magnetometer': '()',
    'microphone': '()',
    'midi': '()',
    'payment': '()',
    'picture-in-picture': '(self)',
    'usb': '()',
}

STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATICFILES_STORAGE = 'django.contrib.staticfiles.storage.ManifestStaticFilesStorage'

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

CORS_ALLOWED_ORIGINS = [
    "https://3.19.150.169",
    "https://www.3.19.150.169",
]