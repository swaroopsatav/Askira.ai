"""
Authentication and authorization middleware.

This module provides middleware for authentication and role-based access control.
"""

from django.http import JsonResponse
from django.urls import resolve
from django.conf import settings
import re

class RoleMiddleware:
    """
    Middleware for role-based access control.
    
    This middleware checks if the user has the required role to access a specific URL.
    It uses URL patterns defined in settings to determine which roles are allowed.
    
    Example settings configuration:
    
    ROLE_PERMISSIONS = [
        {
            'url_pattern': r'^/api/admin/',
            'allowed_roles': ['admin'],
            'exempt_paths': ['/api/admin/public/']
        },
        {
            'url_pattern': r'^/api/moderator/',
            'allowed_roles': ['admin', 'moderator']
        }
    ]
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        # Compile URL patterns from settings for better performance
        self.role_permissions = getattr(settings, 'ROLE_PERMISSIONS', [])
        for permission in self.role_permissions:
            permission['compiled_pattern'] = re.compile(permission['url_pattern'])
            if 'exempt_paths' in permission:
                permission['compiled_exempts'] = [
                    re.compile(path) for path in permission['exempt_paths']
                ]
    
    def __call__(self, request):
        # Skip middleware if user is not authenticated
        if not request.user.is_authenticated:
            return self.get_response(request)
        
        path = request.path
        
        # Check if the current path requires specific roles
        for permission in self.role_permissions:
            if permission['compiled_pattern'].match(path):
                # Check if path is exempt
                if 'compiled_exempts' in permission:
                    if any(pattern.match(path) for pattern in permission['compiled_exempts']):
                        return self.get_response(request)
                
                # Get user roles
                user_roles = self._get_user_roles(request.user)
                
                # Check if user has any of the allowed roles
                if not any(role in permission['allowed_roles'] for role in user_roles):
                    return JsonResponse({
                        'success': False,
                        'message': 'You do not have permission to access this resource',
                        'data': None
                    }, status=403)
                
                break
        
        return self.get_response(request)
    
    def _get_user_roles(self, user):
        """
        Get the roles of a user.
        
        This method can be customized based on how roles are stored in your user model.
        
        Args:
            user: The user object
            
        Returns:
            list: List of role names
        """
        roles = []
        
        # Add basic roles
        if user.is_superuser:
            roles.append('admin')
        if user.is_staff:
            roles.append('staff')
        
        # Add custom roles if available
        if hasattr(user, 'roles'):
            roles.extend(user.roles.all().values_list('name', flat=True))
        elif hasattr(user, 'groups'):
            roles.extend(user.groups.all().values_list('name', flat=True))
        
        return roles