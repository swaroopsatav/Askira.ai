"""
ASGI config for Askira project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from channels.security.websocket import AllowedHostsOriginValidator

# Get the environment from DJANGO_ENV, default to development
env = os.environ.get('DJANGO_ENV', 'development')

# Set the appropriate settings module based on the environment
if env == 'production':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Askira.settings.prod')
elif env == 'testing':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Askira.settings.test')
else:  # Default to development
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Askira.settings.dev')

# Initialize Django ASGI application early to ensure the AppRegistry
# is populated before importing code that may import ORM models.
django_asgi_app = get_asgi_application()

# Import after initializing Django
# import chats.routing

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    # "websocket": AllowedHostsOriginValidator(
    #     AuthMiddlewareStack(
    #         URLRouter(
    #             chats.routing.websocket_urlpatterns
    #         )
    #     )
    # ),
})
