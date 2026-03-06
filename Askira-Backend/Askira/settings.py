"""
Django settings for an Askira project.

This file is deprecated and will be removed in a future version.
Please use the settings module directly:

- For development: python manage.py runserver --settings=Askira.settings.dev
- For production: python manage.py runserver --settings=Askira.settings.prod
- For testing: python manage.py runserver --settings=Askira.settings.test

Or set the DJANGO_SETTINGS_MODULE environment variable:
export DJANGO_SETTINGS_MODULE=Askira.settings.dev

For more information on this file, see
https://docs.djangoproject.com/en/5.2/topics/settings/

For the full list of settings and their values, see
https://docs.djangoproject.com/en/5.2/ref/settings/
"""

import warnings

warnings.warn(
    "Using settings.py is deprecated. Please use the settings module directly "
    "(e.g., Askira.settings.dev) or set the DJANGO_SETTINGS_MODULE environment variable.",
    DeprecationWarning,
    stacklevel=2
)

# Import settings from the settings package based on the DJANGO_ENV environment variable
from .settings import *
