from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    DataProcessingConsentViewSet,
    DataDeletionRequestViewSet,
    DataExportRequestViewSet
)
from .reports import generate_report

app_name = 'compliance'

# Create a router and register our viewsets with it
router = DefaultRouter()
router.register(r'consents', DataProcessingConsentViewSet, basename='consent')
router.register(r'deletion-requests', DataDeletionRequestViewSet, basename='deletion-request')
router.register(r'export-requests', DataExportRequestViewSet, basename='export-request')

# The API URLs are now determined automatically by the router
urlpatterns = [
    path('', include(router.urls)),
    path('reports/', generate_report, name='generate-report'),
]
