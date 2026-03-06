from django.apps import AppConfig


class ComplianceConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'compliance'

    def ready(self):
        """
        Register signal handlers when the app is ready.
        This method is called when the app is loaded.
        """
        # Import signal handlers to register them
        import compliance.signals
