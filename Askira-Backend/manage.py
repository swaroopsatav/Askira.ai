#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).resolve().parent / '.env'
load_dotenv(env_path)


def main():
    """Run administrative tasks."""
    # Get the environment from DJANGO_ENV, default to development
    env = os.environ.get('DJANGO_ENV', 'development')

    # Set the appropriate settings module based on the environment
    if env == 'production':
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Askira.settings.prod')
    elif env == 'testing':
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Askira.settings.test')
    else:  # Default to development
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Askira.settings.dev')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
