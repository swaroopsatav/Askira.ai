"""
This package contains all the views for the core app.
"""
from .csrf_failure import csrf_failure, get_csrf_token
from .index import index

__all__ = ['csrf_failure', 'get_csrf_token', 'index']
