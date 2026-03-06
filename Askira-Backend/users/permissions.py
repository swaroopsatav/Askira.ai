from rest_framework import permissions

class IsVisitor(permissions.BasePermission):
    """
    Custom permission to only allow users with Visitor role to access the view.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_visitor())

class IsStudent(permissions.BasePermission):
    """
    Custom permission to only allow users with Student role to access the view.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_student())

class IsAdmin(permissions.BasePermission):
    """
    Custom permission to only allow users with Admin role to access the view.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and 
                   (request.user.is_admin() or request.user.is_staff or request.user.is_superuser))

class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object to edit it.
    """
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request,
        # so we'll always allow GET, HEAD or OPTIONS requests.
        if request.method in permissions.SAFE_METHODS:
            return True

        # Write permissions are only allowed to the owner of the object.
        return obj == request.user

class IsVerifiedUser(permissions.BasePermission):
    """
    Custom permission to only allow verified users to access the view.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_verified)

class IsActiveUser(permissions.BasePermission):
    """
    Custom permission to only allow active users to access the view.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_active)

class ReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow read-only access.
    """
    def has_permission(self, request, view):
        return request.method in permissions.SAFE_METHODS


class IsStudentOrAdmin(permissions.BasePermission):
    """
    Custom permission to only allow users with Student or Admin role to access the view.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and
                    (request.user.is_student() or request.user.is_admin()))


class IsModerator(permissions.BasePermission):
    """
    Custom permission to only allow users with Admin role to access the view.
    Note: This was previously checking for a non-existent 'moderator' role.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_admin())


def moderator_required(function=None, redirect_field_name='next', login_url=None):
    """
    Decorator for views that checks that the user is an admin,
    redirecting to the log-in page if necessary.
    Note: This was previously checking for a non-existent 'moderator' role.
    """
    from django.contrib.auth.decorators import user_passes_test

    actual_decorator = user_passes_test(
        lambda u: u.is_authenticated and u.is_admin(),
        login_url=login_url,
        redirect_field_name=redirect_field_name,
    )
    if function:
        return actual_decorator(function)
    return actual_decorator
