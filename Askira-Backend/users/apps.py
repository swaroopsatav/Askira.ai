from django.apps import AppConfig

class UsersConfig(AppConfig):
    name = 'users'  # Full Python path to the application
    verbose_name = 'User Management'
    
    def ready(self):
        # Import signals to ensure they're registered
        import users.signals  # noqa