"""
Middleware package.

This package provides middleware for authentication, authorization, and other purposes.
"""

# Import middleware classes for easier access
from .auth import RoleMiddleware
from .app_status import AppStatusMiddleware
from .csrf import EnsureCSRFMiddleware

__all__ = [
    'RoleMiddleware',
    'AppStatusMiddleware',
    'EnsureCSRFMiddleware',
]
