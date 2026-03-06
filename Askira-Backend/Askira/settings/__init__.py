"""
Django settings loader.

This module determines which settings file to load based on the DJANGO_ENV environment variable.
"""

import os

# Load environment-specific settings based on DJANGO_ENV
env = os.environ.get('DJANGO_ENV', 'development')

if env == 'production':
    from .prod import *
elif env == 'testing':
    from .test import *
else:  # Default to development
    from .dev import *

from .celery import app as celery_app

__all__ = ('celery_app',)
