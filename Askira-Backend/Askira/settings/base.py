"""
Django base settings for an Askira project.

These settings are common to all environments.
"""

from pathlib import Path
import os
import dotenv
from decouple import config
import secrets

# Load environment variables from .env file
dotenv.load_dotenv()

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# App status
APP_ACTIVE = os.environ.get('APP_ACTIVE', 'True').lower() == 'true'

# Application definition
INSTALLED_APPS = [
    # Django core apps
    # 'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',  # Required by allauth

    # Third-party apps
    'rest_framework',
    'rest_framework.authtoken',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'corsheaders',
    'drf_spectacular',
    'django_filters',
    'django_redis',
    'redis_sessions',
    'channels',
    'django_extensions',
    'django_celery_beat',
    # 'silk',

    # AllAuth & dj-rest-auth
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'dj_rest_auth',
    'dj_rest_auth.registration',

    # Social providers
    'allauth.socialaccount.providers.google',
    'allauth.socialaccount.providers.facebook',

    # Your apps
    'core.apps.CoreConfig',  # Shared utilities
    'users.apps.UsersConfig',
    'admin.apps.AdminConfig',
    # 'chats.apps.ChatsConfig',
    'progress.apps.ProgressConfig',
    'subscriptions.apps.SubscriptionsConfig',
    'forum.apps.ForumConfig',
    'compliance.apps.ComplianceConfig',
    'focus_training.apps.FocusTrainingConfig',  # Focus training app
    'gemini_chat.apps.GeminiChatConfig',  # Gemini chat integration
    'ai_chat',
]

SITE_ID = 1  # Required by django-allauth

# Base middleware - can be extended in environment-specific settings
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',  # CORS middleware - must be before CommonMiddleware
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'csp.middleware.CSPMiddleware',  # Content Security Policy middleware
    'core.middleware.AppStatusMiddleware',  # App status middleware - checks if app is active
    'subscriptions.middleware.SubscriptionMiddleware',  # Subscription validation middleware
    'core.middleware.auth.RoleMiddleware',  # Role-based access control middleware
    'core.middleware.query_monitoring.QueryMonitoringMiddleware',  # Database query monitoring middleware
    'core.middleware.EnsureCSRFMiddleware',  # Ensure CSRF cookie is set on every response
    'allauth.account.middleware.AccountMiddleware',  # Keep this after AuthenticationMiddleware
]

# Query monitoring settings
SLOW_QUERY_THRESHOLD = 0.1  # Log queries that take more than 100ms
LOG_ALL_QUERIES = False  # Set to True to log all queries (development only)

ROOT_URLCONF = 'Askira.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [
            os.path.join(BASE_DIR, 'templates'),  # Project-level templates
        ],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# Form renderer configuration
FORM_RENDERER = 'django.forms.renderers.DjangoTemplates'

WSGI_APPLICATION = 'Askira.wsgi.application'
ASGI_APPLICATION = 'Askira.asgi.application'

# Channels configuration
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            'hosts': [os.environ.get('REDIS_URL', 'redis://127.0.0.1:6379/0')],
        },
    },
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
        'OPTIONS': {
            'user_attributes': ('username', 'email', 'first_name', 'last_name'),
            'max_similarity': 0.7,
        }
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': 10,
        }
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
    {
        'NAME': 'users.validators.PasswordStrengthValidator',
    },
]

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'Askira-Frontend/static')]

# Media files
MEDIA_URL = 'media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Security Settings
# HTTP Settings (HTTPS disabled)
SECURE_SSL_REDIRECT = False  # Allow HTTP requests without redirecting to HTTPS
SECURE_HSTS_SECONDS = 0  # Disable HSTS
SECURE_HSTS_INCLUDE_SUBDOMAINS = False  # Disable HSTS for subdomains
SECURE_HSTS_PRELOAD = False  # Disable HSTS preloading
SECURE_PROXY_SSL_HEADER = None  # Don't use X-Forwarded-Proto header

# Cookie Security Settings
SESSION_COOKIE_SECURE = False  # Allow sending session cookie over HTTP
CSRF_COOKIE_SECURE = False  # Allow sending CSRF cookie over HTTP
SESSION_COOKIE_SAMESITE = 'Lax'  # Restrict cookie sending to same-site requests
CSRF_COOKIE_SECURE = False  # Set to True in production with HTTPS
CSRF_COOKIE_HTTPONLY = False
CSRF_COOKIE_SAMESITE = 'Lax'  # Restrict cookie sending to same-site requests
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'

# CSRF settings
CSRF_USE_SESSIONS = False
CSRF_COOKIE_HTTPONLY = False  # Allow JavaScript to read the CSRF cookie
CSRF_COOKIE_SECURE = False  # Set to True in production with HTTPS
CSRF_COOKIE_SAMESITE = 'Lax'  # or 'None' if you need cross-site requests
CSRF_HEADER_NAME = 'HTTP_X_CSRFTOKEN'
CSRF_COOKIE_NAME = 'csrftoken'
CSRF_TRUSTED_ORIGINS = [
    'http://localhost:5173',
    'http://127.0.0.1:5173',
    'http://localhost:3000',
    'http://127.0.0.1:3000',
    'http://3.19.150.169'
]
CSRF_FAILURE_VIEW = 'core.views.csrf_failure'

# CORS settings
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOWED_ORIGINS = [
    'http://localhost:5173',
    'http://127.0.0.1:5173',
    'http://localhost:3000',
    'http://127.0.0.1:3000',
    'http://3.19.150.169'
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
    'withcredentials',
    'X-Requested-With',
]
CORS_ALLOW_METHODS = [
    'DELETE',
    'GET',
    'OPTIONS',
    'PATCH',
    'POST',
    'PUT',
]
CORS_PREFLIGHT_MAX_AGE = 86400  # 24 hours

# Session settings
SESSION_COOKIE_NAME = 'sessionid'
SESSION_ENGINE = 'django.contrib.sessions.backends.db'  # or 'django.contrib.sessions.backends.cache'
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
SESSION_COOKIE_SAMESITE = 'Lax'  # or 'None' if you need cross-site requests
SESSION_COOKIE_AGE = 1209600  # 2 weeks in seconds
SESSION_SAVE_EVERY_REQUEST = True  # Save the session to the database on every request
SESSION_COOKIE_DOMAIN = None  # Set to your domain in production

# Redis Session Backend for scalable session handling
SESSION_ENGINE = 'redis_sessions.session'
# Redis session configuration
SESSION_REDIS = {
    'host': os.environ.get('REDIS_HOST', '127.0.0.1'),
    'port': int(os.environ.get('REDIS_PORT', 6379)),
    'db': int(os.environ.get('REDIS_SESSION_DB', 2)),  # Use a separate DB for sessions
    'prefix': 'session',
    'socket_timeout': 5,
    'retry_on_timeout': True,
}

# Chat Session Storage Backend
SESSION_STORAGE_BACKEND = 'redis'

# Chat Session Expiry (in seconds)
CHAT_SESSION_EXPIRY = 1800

# Chat Session Persistence after Browser Close (in seconds)
CHAT_BROWSER_CLOSE_PERSISTENCE = 86400

# Cache configuration using local memory cache
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'unique-snowflake',
    }
}

# Password Hashing Settings
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.Argon2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher',
    'django.contrib.auth.hashers.BCryptSHA256PasswordHasher',
]

# REST Framework settings
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
        'rest_framework.renderers.BrowsableAPIRenderer',
    ],
    'DEFAULT_PARSER_CLASSES': [
        'rest_framework.parsers.JSONParser',
        'rest_framework.parsers.FormParser',
        'rest_framework.parsers.MultiPartParser',
    ],
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/day',
        'user': '1000/day',
        'auth': '5/minute',
        'login': '5/minute',
        'failed_login': '3/minute',
        'sensitive': '3/minute',
        'ip': '10/hour',
        'admin': '60/minute',
        'dj_rest_auth' : '10/minute',
        'metrics': '1000/hour',
        'chat_start': '5/minute',
        'chat_send': '20/minute',
        'chat_email': '5/minute',
        'chat_end': '5/minute',
        'gemini_chat_start': '5/minute',
        'gemini_chat_send': '20/minute',
        'gemini_chat_email': '5/minute',
        'gemini_chat_end': '5/minute',
    },
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
        'rest_framework.throttling.ScopedRateThrottle',
    ],
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'EXCEPTION_HANDLER': 'core.utils.errors.custom_exception_handler',
}

# drf-spectacular settings
SPECTACULAR_SETTINGS = {
    'TITLE': 'Askira API',
    'DESCRIPTION': 'API documentation for the Askira application',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'COMPONENT_SPLIT_REQUEST': True,
    'SCHEMA_PATH_PREFIX': r'/api/v[0-9]',
    'SWAGGER_UI_SETTINGS': {
        'deepLinking': True,
        'persistAuthorization': True,
        'displayOperationId': True,
    },
    'PREPROCESSING_HOOKS': [],
    'SERVE_PERMISSIONS': ['rest_framework.permissions.AllowAny'],
    'REDOC_SETTINGS': {
        'hideDownloadButton': False,
        'hideHostname': False,
    },
}

# Read SECRET_KEY from environment variable
SECRET_KEY = config('DJANGO_SECRET_KEY')

# JWT settings
JWT_SECRET_KEY = config('JWT_SECRET_KEY')

# SimpleJWT settings
from datetime import timedelta
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=15),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': JWT_SECRET_KEY,
    'VERIFYING_KEY': None,
    'AUDIENCE': config('JWT_AUDIENCE', default=None),
    'ISSUER': config('JWT_ISSUER', default=None),
    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_HEADER_NAME': 'HTTP_AUTHORIZATION',
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
    'TOKEN_TYPE_CLAIM': 'token_type',
    'JTI_CLAIM': 'jti',
    'TOKEN_USER_CLASS': 'users.User',
    'SLIDING_TOKEN_REFRESH_EXP_CLAIM': 'refresh_exp',
    'SLIDING_TOKEN_LIFETIME': timedelta(minutes=15),
    'SLIDING_TOKEN_REFRESH_LIFETIME': timedelta(days=1),
    'LEEWAY': 10,
    'AUTH_COOKIE': 'access_token',
    'AUTH_COOKIE_DOMAIN': None,
    'AUTH_COOKIE_SECURE': False,
    'AUTH_COOKIE_HTTP_ONLY': True,
    'AUTH_COOKIE_PATH': '/',
    'AUTH_COOKIE_SAMESITE': 'Lax',
    'USER_ID_CLAIM_INVALIDATION': True,
    'TOKEN_OBTAIN_SERIALIZER': 'rest_framework_simplejwt.serializers.TokenObtainPairSerializer',
    'TOKEN_REFRESH_SERIALIZER': 'rest_framework_simplejwt.serializers.TokenRefreshSerializer',
    'TOKEN_VERIFY_SERIALIZER': 'rest_framework_simplejwt.serializers.TokenVerifySerializer',
}

AUTH_USER_MODEL = 'users.User'

AUTHENTICATION_BACKENDS = [
    'users.auth_backends.BanCheckingModelBackend',
    'django.contrib.auth.backends.ModelBackend',
    'allauth.account.auth_backends.AuthenticationBackend',
]

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
        'json': {
            'format': '{"time": "%(asctime)s", "level": "%(levelname)s", "message": "%(message)s", "module": "%(module)s", "process": "%(process)d", "thread": "%(thread)d"}',
            'class': 'logging.Formatter',
        },
    },
    'filters': {
        'require_debug_true': {
            '()': 'django.utils.log.RequireDebugTrue',
        },
        'require_debug_false': {
            '()': 'django.utils.log.RequireDebugFalse',
        },
    },
    'handlers': {
        'console': {
            'level': 'INFO',
            'filters': ['require_debug_true'],
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
        'file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': os.path.join(BASE_DIR, 'logs', 'Askira.log'),
            'maxBytes': 1024 * 1024 * 10,
            'backupCount': 10,
            'formatter': 'verbose',
        },
        'error_file': {
            'level': 'ERROR',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': os.path.join(BASE_DIR, 'logs', 'error.log'),
            'maxBytes': 1024 * 1024 * 10,
            'backupCount': 10,
            'formatter': 'verbose',
        },
        'mail_admins': {
            'level': 'ERROR',
            'filters': ['require_debug_false'],
            'class': 'django.utils.log.AdminEmailHandler',
            'formatter': 'verbose',
        },
        'json_file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': os.path.join(BASE_DIR, 'logs', 'json.log'),
            'maxBytes': 1024 * 1024 * 10,
            'backupCount': 10,
            'formatter': 'json',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file', 'mail_admins'],
            'level': 'INFO',
            'propagate': True,
        },
        'django.request': {
            'handlers': ['error_file', 'mail_admins'],
            'level': 'ERROR',
            'propagate': False,
        },
        'django.security': {
            'handlers': ['error_file', 'mail_admins'],
            'level': 'ERROR',
            'propagate': False,
        },
        'users': {
            'handlers': ['console', 'file', 'error_file', 'json_file'],
            'level': 'INFO',
            'propagate': False,
        },
        'admin': {
            'handlers': ['console', 'file', 'error_file', 'json_file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}

os.makedirs(os.path.join(BASE_DIR, 'logs'), exist_ok=True)

EMAIL_USE_TLS = os.environ.get('EMAIL_USE_TLS', 'True').lower() == 'true'

STRIPE_SECRET_KEY = config("STRIPE_SECRET_KEY")
STRIPE_PUBLISHABLE_KEY = config("STRIPE_PUBLISHABLE_KEY")
STRIPE_API_VERSION = config("STRIPE_API_VERSION")

SOCIALACCOUNT_PROVIDERS = {
    'facebook': {
        'APP': {
            'client_id': config('FACEBOOK_APP_ID'),
            'secret': config('FACEBOOK_APP_SECRET'),
            'key': '',
        },
        'METHOD': 'oauth2',
        'SCOPE': ['email', 'public_profile'],
        'AUTH_PARAMS': {'auth_type': 'reauthenticate'},
        'INIT_PARAMS': {'cookie': True},
        'FIELDS': [
            'id',
            'first_name',
            'last_name',
            'middle_name',
            'name',
            'name_format',
            'picture',
            'short_name',
            'email',
        ],
        'EXCHANGE_TOKEN': True,
        'VERIFIED_EMAIL': False,
        'VERSION': 'v18.0',
    },
    'google': {
        'APP': {
            'client_id': config('GOOGLE_CLIENT_ID'),
            'secret': config('GOOGLE_CLIENT_SECRET'),
            'key': '',
        },
        'SCOPE': [
            'profile',
            'email',
        ],
        'AUTH_PARAMS': {
            'access_type': 'online',
        }
    }
}

ACCOUNT_UNIQUE_EMAIL = True
ACCOUNT_EMAIL_REQUIRED = True
ACCOUNT_EMAIL_VERIFICATION = 'mandatory'
ACCOUNT_LOGIN_METHODS = {'username', 'email'}

ACCOUNT_SIGNUP_FIELDS = ['email*', 'username*', 'password1*', 'password2*']

SOCIALACCOUNT_EMAIL_VERIFICATION = 'none'
SOCIALACCOUNT_AUTO_SIGNUP = True
SOCIALACCOUNT_ADAPTER = 'users.adapters.CustomSocialAccountAdapter'

SYSTEM_MODERATOR_ID = config('SYSTEM_MODERATOR_ID', default=1, cast=int)

AI_PARAMETERS = {
    'model': 'gpt-4o',
    'max_tokens': 500,
    'temperature': 0.5,
    'top_p': 1.0,
    'frequency_penalty': 0.2,
    'presence_penalty': 0.2,
}

OPENAI_MAX_TOKENS = 3000
OPENAI_TOKEN_BUFFER = 500
OPENAI_CONTEXT_OPTIMIZATION = 'balanced'

AI_SAFETY_THRESHOLD = config('AI_SAFETY_THRESHOLD', default=70, cast=int)
AUTO_REDACT_PII = config('AUTO_REDACT_PII', default=True, cast=bool)

STUDENT_AI_SAFETY_THRESHOLD = config('STUDENT_AI_SAFETY_THRESHOLD', default=80, cast=int)
ENABLE_STUDENT_MODERATION = config('ENABLE_STUDENT_MODERATION', default=True, cast=bool)

ENABLE_AUTO_MODERATION = config('ENABLE_AUTO_MODERATION', default=True, cast=bool)
CONTENT_APPROPRIATENESS_THRESHOLD = config('CONTENT_APPROPRIATENESS_THRESHOLD', default=70, cast=int)
AUTO_FLAG_THRESHOLD = config('AUTO_FLAG_THRESHOLD', default=60, cast=int)
AUTO_HIDE_THRESHOLD = config('AUTO_HIDE_THRESHOLD', default=30, cast=int)

USE_OPENAI_MODERATION = config('USE_OPENAI_MODERATION', default=True, cast=bool)
OPENAI_MODERATION_WEIGHT = config('OPENAI_MODERATION_WEIGHT', default=0.7, cast=float)

GEMINI_API_KEY = config('GEMINI_API_KEY')

AES_SECRET_KEY = config('AES_SECRET_KEY', default=None)
AES_CURRENT_KEY_VERSION = config('AES_CURRENT_KEY_VERSION', default=1, cast=int)
AES_KEY_ROTATION_PERIOD = config('AES_KEY_ROTATION_PERIOD', default=90, cast=int)
AES_LAST_KEY_ROTATION = config('AES_LAST_KEY_ROTATION', default=None)

ACCOUNT_LOGIN_METHODS = {"username", "email"}

SENTRY_DSN = os.environ.get('SENTRY_DSN')
SENTRY_ENVIRONMENT = os.environ.get('SENTRY_ENVIRONMENT', 'production')

if SENTRY_DSN:
    import sentry_sdk
    from sentry_sdk.integrations.django import DjangoIntegration
    sentry_sdk.init(
        dsn=SENTRY_DSN,
        integrations=[DjangoIntegration()],
        environment=SENTRY_ENVIRONMENT,
        traces_sample_rate=0.1,
        send_default_pii=True,
    )

from django.core.checks import register, Error

@register()
def check_gemini_api_key(app_configs, **kwargs):
    from django.conf import settings
    errors = []
    if not getattr(settings, 'GEMINI_API_KEY', None):
        errors.append(Error('GEMINI_API_KEY is not set in environment or .env file.'))
    return errors

@register()
def check_email_settings(app_configs, **kwargs):
    from django.conf import settings
    errors = []
    if not getattr(settings, 'EMAIL_HOST_USER', None):
        errors.append(Error('EMAIL_HOST_USER is not set in environment or .env file.'))
    if not getattr(settings, 'EMAIL_HOST_PASSWORD', None):
        errors.append(Error('EMAIL_HOST_PASSWORD is not set in environment or .env file.'))
    if not getattr(settings, 'EMAIL_HOST', None):
        errors.append(Error('EMAIL_HOST is not set in environment or .env file.'))
    return errors

# AI Chat Settings
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY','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')
AI_CHAT_SETTINGS = {
    'DEFAULT_MODEL': 'gpt-4o',  # Changed from gpt-4o to gpt-3.5-turbo
    'MAX_TOKENS': 1000,
    'TEMPERATURE': 0.7,
    'SYSTEM_PROMPT': (
        "You are a helpful AI assistant for students. "
        "Help with study techniques, focus-building, and time management. "
        "Encourage critical thinking by asking guiding questions. "
        "Provide step-by-step guidance without giving direct answers. "
        "Be supportive and motivational."
    ),
    'EMAIL_SUBJECT': 'Your Chat Summary: {chat_title}',
    'EMAIL_FROM': os.environ.get('DEFAULT_FROM_EMAIL', 'noreply@askirademo.com'),
}

# Site settings
SITE_NAME = os.environ.get('SITE_NAME', 'Askira')
SITE_DOMAIN = os.environ.get('SITE_DOMAIN', 'localhost:8000')

# Static files
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
LOGO_PATH = os.path.join(STATIC_ROOT, 'img', 'logo.png')  # Optional

# For development
DEFAULT_FROM_EMAIL = 'noreply@example.com'
SITE_NAME = 'Askira'  # Your site name

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# Email settings
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'  # Or your SMTP server
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER="swaroopsatav2468@gmail.com"
EMAIL_HOST_PASSWORD='uachmevzmvygpote'
DEFAULT_FROM_EMAIL="no-reply@gmail.com"

# Frontend URL for email links
FRONTEND_URL = 'https://localhost:5173'

# App name for emails
APP_NAME = 'Askira.ai'

# Report settings
REPORT_RETENTION_DAYS = 90
SEND_WEEKLY_REPORT_EMAILS = True

# Celery config
CELERY_BROKER_URL = 'redis://localhost:6379/0'  # or your Redis server
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_TIMEZONE = 'Asia/Kolkata'  # or your preferred timezone

from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    'daily-study-reports': {
        'task': 'progress.tasks.send_daily_reports',
        'schedule': crontab(hour=7, minute=0),
    },
    'weekly-study-reports': {
        'task': 'progress.tasks.send_weekly_reports',
        'schedule': crontab(hour=7, minute=0, day_of_week=1),  # Monday
    },
}
