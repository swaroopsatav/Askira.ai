from django.urls import path, include, re_path
from django.conf import settings
from django.contrib import admin
from drf_spectacular.contrib import rest_framework
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from admin.views import AdminUserAPIView
from admin.static_page_views import static_page_view, static_page_list
from .views import subscription_page

v1_patterns = [
    path('users/', include('users.urls')),
    path('admin-api/', include('admin.urls')),
    path('ai-chat/', include('ai_chat.urls')),  # Include AI chat app URLs
    path('progress/', include('progress.urls')),
    path('subscriptions/', include('subscriptions.urls')),  # Include subscriptions app URLs
    path('forum/', include('forum.urls')),  # Include forum app URLs
    path('compliance/', include('compliance.urls')),  # Include compliance app URLs
    path('', include('core.urls')),  # Include core app URLs at the root of API v1/
    path('focus-training/', include('focus_training.urls')),  # Include focus training app URLs
    path('gemini_chat/', include('gemini_chat.urls')),  # Include gemini chat app URLs
]
# Admin API patterns (not versioned)
# admin_patterns = [
#     # Directly link AdminUserAPIView since ViewSet was replaced
# ]

urlpatterns = [
    # Django admin
    # path('admin/', admin.site.urls),

    # Health check endpoint for load balancer
    path('health/', include('core.urls')),

    # Versioned API endpoints
    re_path(r'^api/(?P<version>(v1|v2))/', include(v1_patterns)),

    # Admin API (not versioned for backward compatibility)
    # path('admin-api/', include(v1_patterns)),
    # API Schema documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    path('auth/', include('allauth.socialaccount.urls')),
    path('dj-rest-auth/', include('dj_rest_auth.urls')),
    path('dj-rest-auth/registration/', include('dj_rest_auth.registration.urls')),

    # Security endpoints (not versioned)
    path('security/', include('core.security.urls')),

    # Static pages
    path('pages/', static_page_list, name='static-pages'),
    path('pages/<slug:slug>/', static_page_view, name='static-page'),
    path('subscription/', subscription_page, name='subscription_page'),
]

# # Add Django Silk URLs only in development mode
# if settings.DEBUG:
#     urlpatterns += [
#         path('silk/', include('silk.urls', namespace='silk')),
#     ]
