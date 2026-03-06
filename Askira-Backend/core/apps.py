"""
Core app configuration.
"""

from django.apps import AppConfig


class CoreConfig(AppConfig):
    """
    Configuration for the core app.
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'
    verbose_name = 'Core Utilities'

    def ready(self):
        """
        Perform initialization tasks when the app is ready.
        """
        # Import any signals or perform other initialization here
        pass
