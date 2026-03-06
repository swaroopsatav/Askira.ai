"""
URL patterns for security-related views.

This module defines URL patterns for security-related views, including:
- CSP violation reporting
- Security monitoring and logging
"""

from django.urls import path
from . import views

app_name = 'security'

urlpatterns = [
    # CSP violation reporting endpoints
    path('csp-report/', views.csp_report, name='csp-report'),
    path('api/csp-report/', views.CSPReportView.as_view(), name='api-csp-report'),
]