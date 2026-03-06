import logging
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from ..serializers import UserProfileSerializer, DetailedUserProfileSerializer
from ..models import User
from ..permissions import IsOwnerOrReadOnly, IsActiveUser
from core.utils.cache import cache_response, invalidate_cache, clear_user_cache

# Set up logging
logger = logging.getLogger(__name__)


class ProfileView(viewsets.ModelViewSet):
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly, IsActiveUser]
    queryset = User.objects.all()
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options', 'put']
    filterset_fields = ['username', 'email', 'is_verified', 'is_active']
    search_fields = ['username', 'email', 'firstname', 'lastname', 'nickname', 'bio']
    ordering_fields = ['username', 'date_joined', 'last_login']
    ordering = ['-date_joined']  # Default ordering

    def get_queryset(self):
        # Allow admins to see all profiles, but regular users can only see their own
        if self.request.user.is_staff or self.request.user.is_superuser:
            return self.queryset
        # Regular users can only see their own profile
        return self.queryset.filter(id=self.request.user.id)

    def get_object(self):
        # For the 'me' action, always return the current user
        if self.action == 'me':
            return self.request.user

        # For other actions, if the user is not an admin and trying to access another user's profile,
        # return the current user. Otherwise, use the default behavior.
        if (self.action in ['retrieve', 'update', 'partial_update', 'destroy', 'check_completeness'] and
                not (self.request.user.is_staff or self.request.user.is_superuser)):
            return self.request.user

        return super().get_object()

    def list(self, request, *args, **kwargs):
        # If the user is an admin, they can see a list of all users
        if request.user.is_staff or request.user.is_superuser:
            queryset = self.filter_queryset(self.get_queryset())
            page = self.paginate_queryset(queryset)

            if page is not None:
                serializer = self.get_serializer(page, many=True)
                logger.info(f"Admin {request.user.username} viewed user profiles list")
                return self.get_paginated_response(serializer.data)

            serializer = self.get_serializer(queryset, many=True)
            logger.info(f"Admin {request.user.username} viewed user profiles list")
            return Response(serializer.data)

        # Regular users can only see their own profile
        instance = request.user
        logger.info(f"User profile viewed: {instance.username} (ID: {instance.id})")
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        logger.info(f"User profile retrieved: {instance.username} (ID: {instance.id})")
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        logger.info(f"User profile created: {serializer.instance.username} (ID: {serializer.instance.id})")
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        # Update profile completion status
        self.update_profile_completion(instance)

        # Invalidate cache for this user
        clear_user_cache(instance.id)

        logger.info(f"User profile updated: {instance.username} (ID: {instance.id})")
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        username = instance.username
        user_id = instance.id
        self.perform_destroy(instance)
        logger.info(f"User profile deleted: {username} (ID: {user_id})")
        return Response(status=status.HTTP_204_NO_CONTENT)

    def perform_create(self, serializer):
        serializer.save()

    def perform_update(self, serializer):
        serializer.save()

    def perform_destroy(self, instance):
        instance.delete()

    @action(detail=False, methods=['get', 'patch', 'put'], url_path='me')
    def me(self, request, *args, **kwargs):
        """Custom endpoint for current user profile GET/PATCH/PUT"""
        instance = request.user
        if request.method in ['PATCH', 'PUT']:
            serializer = self.get_serializer(instance, data=request.data, partial=(request.method == 'PATCH'))
            serializer.is_valid(raise_exception=True)
            serializer.save()

            # Update profile completion status
            self.update_profile_completion(instance)

            # Invalidate cache for this user
            clear_user_cache(instance.id)

            logger.info(f"User profile updated via /me: {instance.username} (ID: {instance.id})")
            return Response(serializer.data)
        else:
            # Use cached response for GET requests
            return self._get_cached_profile(request, instance)

    @cache_response(timeout=3600, key_prefix="user_profile")  # Cache for 1 hour
    def _get_cached_profile(self, request, instance):
        """Helper method to get cached user profile"""
        serializer = self.get_serializer(instance)
        logger.info(f"User profile viewed via /me: {instance.username} (ID: {instance.id})")
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='check')
    def check_completeness(self, request, *args, **kwargs):
        """Check if the user profile is complete"""
        return self._get_cached_completeness(request, request.user)

    def update_profile_completion(self, user):
        """
        Update the user's profile completion status.
        This method calculates the completeness and updates the user model fields.
        """
        incomplete_fields = []

        # Define required fields for a complete profile
        required_fields = {
            'email': user.email,
            'username': user.username,
            'firstname': user.firstname,
            'lastname': user.lastname,
            'nickname': user.nickname,
            'bio': user.bio,
            'profile_picture': user.profile_picture
        }

        # Check incomplete fields
        incomplete_fields = [field for field, value in required_fields.items() if not value]

        # Calculate completeness percentage
        total_fields = len(required_fields)
        complete_fields = total_fields - len(incomplete_fields)
        completeness_percentage = round((complete_fields / total_fields) * 100, 2)

        try:
            # Update user model with completion data
            user.profile_completion_percentage = completeness_percentage
            user.profile_incomplete_fields = incomplete_fields
            user.profile_completion_checked_at = timezone.now()
            user.save(update_fields=[
                'profile_completion_percentage',
                'profile_incomplete_fields',
                'profile_completion_checked_at'
            ])
        except Exception as e:
            logger.error(f"Error updating profile completion for user {user.id}: {str(e)}")

        logger.info(f"Profile completeness updated for user: {user.username} (ID: {user.id})")

        return {
            'is_complete': len(incomplete_fields) == 0,
            'completeness_percentage': completeness_percentage,
            'incomplete_fields': incomplete_fields
        }

    @cache_response(timeout=3600, key_prefix="profile_completeness")  # Cache for 1 hour
    def _get_cached_completeness(self, request, user):
        """Helper method to get cached profile completeness"""
        # Update the profile completion status
        completion_data = self.update_profile_completion(user)
        return Response({
            'status': 'success',
            **completion_data
        })

    @action(detail=False, methods=['get'], url_path='detailed')
    def detailed_profile(self, request, *args, **kwargs):
        """
        Get detailed profile information for the current user.
        This endpoint provides more comprehensive user data including subscription information.
        """
        instance = request.user
        return self._get_cached_detailed_profile(request, instance)

    @action(detail=True, methods=['get'], url_path='detailed')
    def detailed_profile_by_id(self, request, *args, **kwargs):
        """
        Get detailed profile information for a specific user by ID.
        This endpoint provides more comprehensive user data including subscription information.
        Only administrators can access other users' detailed profiles.
        """
        if not request.user.is_staff and not request.user.is_superuser:
            return Response(
                {"detail": "You do not have permission to view this user's detailed profile."},
                status=status.HTTP_403_FORBIDDEN
            )

        instance = self.get_object()
        return self._get_cached_detailed_profile(request, instance)

    @cache_response(timeout=3600, key_prefix="detailed_user_profile")  # Cache for 1 hour
    def _get_cached_detailed_profile(self, request, instance):
        """Helper method to get cached detailed user profile"""
        serializer = DetailedUserProfileSerializer(instance)
        logger.info(f"Detailed user profile viewed: {instance.username} (ID: {instance.id})")
        return Response(serializer.data)
