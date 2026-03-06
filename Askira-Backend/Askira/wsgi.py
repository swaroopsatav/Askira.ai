"""
WSGI config for Askira project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(env_path)

from django.core.wsgi import get_wsgi_application

# Get the environment from DJANGO_ENV, default to development
env = os.environ.get('DJANGO_ENV', 'development')

# Set the appropriate settings module based on the environment
if env == 'production':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Askira.settings.prod')
elif env == 'testing':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Askira.settings.test')
else:  # Default to development
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Askira.settings.dev')

application = get_wsgi_application()
