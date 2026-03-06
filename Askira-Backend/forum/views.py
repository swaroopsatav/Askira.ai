from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from django.db.models import F, Q
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from users.models import User
from .models import (
    ForumCategory, Thread, Reply, ThreadLike, ReplyLike, Report, UserBan, 
    StudyGroup, StudyGroupMembership, StudyGroupPost, StudyGroupComment, 
    StudyGroupResource, StudyGroupEvent, StudyGroupEventAttendee
)
from .analytics import get_forum_activity_analytics
from .serializers import (
    ForumCategorySerializer, ThreadListSerializer, ThreadDetailSerializer, 
    ThreadCreateUpdateSerializer, ReplySerializer, ReplyCreateUpdateSerializer,
    ThreadLikeSerializer, ReplyLikeSerializer, ReportSerializer, 
    ReportUpdateSerializer, UserBanSerializer, StudyGroupListSerializer,
    StudyGroupDetailSerializer, StudyGroupCreateUpdateSerializer,
    StudyGroupMembershipSerializer, StudyGroupMembershipCreateUpdateSerializer,
    StudyGroupPostListSerializer, StudyGroupPostDetailSerializer, StudyGroupPostCreateUpdateSerializer,
    StudyGroupCommentSerializer, StudyGroupCommentCreateUpdateSerializer,
    StudyGroupResourceListSerializer, StudyGroupResourceDetailSerializer, StudyGroupResourceCreateUpdateSerializer,
    StudyGroupEventListSerializer, StudyGroupEventDetailSerializer, StudyGroupEventCreateUpdateSerializer,
    StudyGroupEventAttendeeSerializer, StudyGroupEventAttendeeCreateUpdateSerializer
)
from users.permissions import IsAdmin
from users.mixins import APIResponseMixin
from rest_framework.permissions import IsAdminUser
from rest_framework import viewsets, permissions, filters
from .models import Topic
from .serializers import TopicSerializer

class ForumCategoryViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """
    API endpoint for forum categories
    """
    serializer_class = ForumCategorySerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'order', 'created_at']
    ordering = ['order', 'name']

    def get_queryset(self):
        """
        Filter categories based on user role.
        """
        user = self.request.user

        # For unauthenticated users, only show public categories
        if not user.is_authenticated:
            return ForumCategory.objects.filter(user_role='all')

        # Use the model method to get categories for the user
        return ForumCategory.get_categories_for_user(user)

    def get_permissions(self):
        """
        Only admins can create, update or delete categories
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsAdmin()]
        return super().get_permissions()

class ThreadViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """
    API endpoint for forum threads
    """
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'author', 'is_pinned']
    search_fields = ['title', 'content']
    ordering_fields = ['created_at', 'updated_at', 'views_count']
    ordering = ['-is_pinned', '-created_at']

    def get_queryset(self):
        """
        Filter threads based on user role.
        """
        user = self.request.user

        # For unauthenticated users, only show threads in public categories
        if not user.is_authenticated:
            public_categories = ForumCategory.objects.filter(user_role='all')
            return Thread.objects.filter(category__in=public_categories)

        # Use the model method to get threads for the user
        return Thread.get_threads_for_user(user)

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated, IsAdmin])
    def analytics(self, request, *args, **kwargs):
        """
        Get forum activity analytics
        """
        days = request.query_params.get('days', 30)
        try:
            days = int(days)
        except ValueError:
            days = 30

        analytics_data = get_forum_activity_analytics(days=days)
        return Response(analytics_data)

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return ThreadCreateUpdateSerializer
        elif self.action == 'retrieve':
            return ThreadDetailSerializer
        return ThreadListSerializer

    def get_permissions(self):
        """
        - Anyone can view threads
        - Only students and admins can create threads for community support
        - Only the author or admin can update/delete threads
        - Only admins can pin/lock threads
        """
        if self.action == 'list' or self.action == 'retrieve':
            return [permissions.AllowAny()]
        elif self.action == 'create':
            return [permissions.IsAuthenticated()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated()]
        return super().get_permissions()

    def retrieve(self, request, *args, **kwargs):
        """
        Increment the views_count when a thread is retrieved
        """
        instance = self.get_object()
        instance.views_count = F('views_count') + 1
        instance.save()
        instance.refresh_from_db()  # Refresh to get the updated views_count
        return super().retrieve(request, *args, **kwargs)

    def perform_create(self, serializer):
        user = self.request.user
        category = serializer.validated_data.get('category')

        # Check if the user has access to the category
        if not category.can_user_access(user):
            self.permission_denied(
                self.request,
                message=f"You don't have permission to create threads in the {category.name} category."
            )

        # Check if the user is a student or admin for student-only categories
        if category.user_role == 'student' and not user.is_student():
            self.permission_denied(
                self.request,
                message="Only students can create threads in this category."
            )

        serializer.save(author=user)

    def perform_update(self, serializer):
        instance = self.get_object()
        # Check if user is author or admin
        if self.request.user == instance.author or self.request.user.is_admin():
            # Only admins and students can pin threads, only admins can lock threads
            if 'is_locked' in serializer.validated_data:
                if not self.request.user.is_admin():
                    serializer.validated_data.pop('is_locked', None)

            # For pinning, allow both admins and students
            if 'is_pinned' in serializer.validated_data:
                if not (self.request.user.is_admin() or self.request.user.is_student()):
                    serializer.validated_data.pop('is_pinned', None)

            serializer.save()
        else:
            self.permission_denied(self.request)

    def perform_destroy(self, instance):
        # Check if user is author or admin
        if self.request.user == instance.author or self.request.user.is_admin():
            instance.delete()
        else:
            self.permission_denied(self.request)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def like(self, request, pk=None):
        """
        Like or unlike a thread
        """
        thread = self.get_object()
        user = request.user

        # Check if the user has already liked this thread
        like, created = ThreadLike.objects.get_or_create(thread=thread, user=user)

        if not created:
            # User already liked this thread, so unlike it
            like.delete()
            return self.success_response(message="Thread unliked successfully")

        return self.success_response(message="Thread liked successfully")

class ReplyViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """
    API endpoint for thread replies
    """
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['thread', 'author', 'is_solution']
    search_fields = ['content']
    ordering_fields = ['created_at', 'updated_at']
    ordering = ['created_at']

    def get_queryset(self):
        """
        Filter replies based on user role.
        """
        user = self.request.user

        # For unauthenticated users, only show replies to threads in public categories
        if not user.is_authenticated:
            public_categories = ForumCategory.objects.filter(user_role='all')
            return Reply.objects.filter(thread__category__in=public_categories)

        # For authenticated users, show replies to threads in categories they can access
        accessible_categories = ForumCategory.get_categories_for_user(user)
        return Reply.objects.filter(thread__category__in=accessible_categories)

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return ReplyCreateUpdateSerializer
        return ReplySerializer

    def get_permissions(self):
        """
        - Anyone can view replies
        - Only students and admins can create replies for community support
        - Only the author or admin can update/delete replies
        - Only thread author or admin can mark a reply as solution
        """
        if self.action == 'list' or self.action == 'retrieve':
            return [permissions.AllowAny()]
        elif self.action == 'create':
            return [permissions.IsAuthenticated()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated()]
        return super().get_permissions()

    def perform_create(self, serializer):
        user = self.request.user
        thread = serializer.validated_data.get('thread')

        # Check if the user has access to the thread's category
        if not thread.category.can_user_access(user):
            self.permission_denied(
                self.request,
                message=f"You don't have permission to reply to threads in the {thread.category.name} category."
            )

        # Check if the user is a student or admin for student-only categories
        if thread.category.user_role == 'student' and not user.is_student():
            self.permission_denied(
                self.request,
                message="Only students can reply to threads in this category."
            )

        serializer.save(author=user)

    def perform_update(self, serializer):
        instance = self.get_object()
        # Check if user is author or admin
        if self.request.user == instance.author or self.request.user.is_admin():
            # Only thread author or admin can mark as solution
            if 'is_solution' in serializer.validated_data and serializer.validated_data['is_solution']:
                thread = instance.thread
                if self.request.user != thread.author and not self.request.user.is_admin():
                    serializer.validated_data.pop('is_solution', None)
            serializer.save()
        else:
            self.permission_denied(self.request)

    def perform_destroy(self, instance):
        # Check if user is author or admin
        if self.request.user == instance.author or self.request.user.is_admin():
            instance.delete()
        else:
            self.permission_denied(self.request)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def like(self, request, pk=None):
        """
        Like or unlike a reply
        """
        reply = self.get_object()
        user = request.user

        # Check if the user has already liked this reply
        like, created = ReplyLike.objects.get_or_create(reply=reply, user=user)

        if not created:
            # User already liked this reply, so unlike it
            like.delete()
            return self.success_response(message="Reply unliked successfully")

        return self.success_response(message="Reply liked successfully")

class ReportViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """
    API endpoint for content reports
    """
    queryset = Report.objects.all()
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['content_type', 'status', 'reporter', 'reviewed_by']
    ordering_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return ReportUpdateSerializer
        return ReportSerializer

    def get_permissions(self):
        """
        - Only admins can list all reports
        - Authenticated users can create reports
        - Only admins can update/delete reports
        """
        if self.action == 'list':
            return [permissions.IsAuthenticated(), IsAdmin()]
        elif self.action == 'create':
            return [permissions.IsAuthenticated()]
        elif self.action in ['retrieve', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsAdmin()]
        return super().get_permissions()

    def perform_create(self, serializer):
        serializer.save(reporter=self.request.user)

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def my_reports(self, request):
        """
        List reports created by the current user
        """
        reports = Report.objects.filter(reporter=request.user)
        page = self.paginate_queryset(reports)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(reports, many=True)
        return Response(serializer.data)

    @api_view(['GET'])
    @permission_classes([IsAdminUser])
    def moderator_pending_reports(request):
        """
        List all pending reports for moderator review.
        """
        pending_reports = Report.objects.filter(status='pending').order_by('-created_at')
        serializer = ReportSerializer(pending_reports, many=True)
        return Response(serializer.data)

class UserBanViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """
    API endpoint for user bans
    """
    queryset = UserBan.objects.all()
    serializer_class = UserBanSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['user', 'banned_by', 'is_active']
    ordering_fields = ['start_date', 'end_date']
    ordering = ['-start_date']

    def perform_create(self, serializer):
        serializer.save(banned_by=self.request.user)

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """
        Activate a ban
        """
        ban = self.get_object()
        ban.is_active = True
        ban.save()
        return self.success_response(message="Ban activated successfully")

    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """
        Deactivate a ban
        """
        ban = self.get_object()
        ban.is_active = False
        ban.save()
        return self.success_response(message="Ban deactivated successfully")

from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from .models import StudyGroup, StudyGroupMembership
from .serializers import (
    StudyGroupSerializer,
    StudyGroupDetailSerializer,
    StudyGroupListSerializer,
    StudyGroupCreateUpdateSerializer,
)
from users.models import User  # Replace with your actual user model import
from core.mixins import APIResponseMixin  # If you have this

class StudyGroupViewSet(APIResponseMixin, viewsets.ModelViewSet):
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['created_by', 'is_private']
    search_fields = ['name', 'description']
    ordering_fields = ['created_at', 'updated_at', 'name']
    ordering = ['-created_at']
    queryset = StudyGroup.objects.all()
    serializer_class = StudyGroupSerializer


    def get_queryset(self):
        queryset = StudyGroup.objects.all()
        board_id = self.kwargs.get('board_pk')
        if board_id:
            queryset = queryset.filter(board_id=board_id)

        user = self.request.user
        if not user.is_authenticated:
            return queryset.filter(is_private=False)
        if user.is_admin():
            return queryset

        user_groups = user.study_groups.values_list('id', flat=True)
        return queryset.filter(Q(is_private=False) | Q(id__in=user_groups))

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return StudyGroupCreateUpdateSerializer
        elif self.action == 'retrieve':
            return StudyGroupDetailSerializer
        return StudyGroupListSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        user = self.request.user
        if not (user.is_student() or user.is_admin()):
            self.permission_denied(
                self.request,
                message="Only students can create study groups."
            )
        serializer.save(created_by=user)

    def perform_update(self, serializer):
        instance = self.get_object()
        user = self.request.user
        if (user == instance.created_by or user.is_admin() or
            StudyGroupMembership.objects.filter(
                user=user, study_group=instance, role__in=['admin', 'moderator']
            ).exists()):
            serializer.save()
        else:
            self.permission_denied(self.request)

    def perform_destroy(self, instance):
        user = self.request.user
        if user == instance.created_by or user.is_admin():
            instance.delete()
        else:
            self.permission_denied(self.request)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def join(self, request, pk=None, board_pk=None):
        group = self.get_object()
        user = request.user

        if not (user.is_student() or user.is_admin()):
            return self.error_response("Only students can join groups.", status.HTTP_403_FORBIDDEN)
        if group.is_private:
            return self.error_response("Private group. Invitation required.", status.HTTP_403_FORBIDDEN)
        if StudyGroupMembership.objects.filter(user=user, study_group=group).exists():
            return self.error_response("Already a member.", status.HTTP_400_BAD_REQUEST)

        StudyGroupMembership.objects.create(user=user, study_group=group, role='member')
        return self.success_response("Joined successfully.")

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def leave(self, request, pk=None, board_pk=None):
        group = self.get_object()
        user = request.user

        if user == group.created_by:
            return self.error_response("Creator cannot leave. Delete or transfer ownership.", status.HTTP_400_BAD_REQUEST)

        membership = StudyGroupMembership.objects.filter(user=user, study_group=group).first()
        if not membership:
            return self.error_response("Not a member of this group.", status.HTTP_400_BAD_REQUEST)

        membership.delete()
        return self.success_response("Left group successfully.")

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def invite(self, request, pk=None, board_pk=None):
        group = self.get_object()
        user = request.user
        invited_user_id = request.data.get('user_id')

        if not invited_user_id:
            return self.error_response("User ID is required.", status.HTTP_400_BAD_REQUEST)

        if not (user == group.created_by or user.is_admin() or
                StudyGroupMembership.objects.filter(user=user, study_group=group, role__in=['admin', 'moderator']).exists()):
            return self.permission_denied(request)

        try:
            invited_user = User.objects.get(id=invited_user_id)
        except User.DoesNotExist:
            return self.error_response("User not found.", status.HTTP_404_NOT_FOUND)

        if StudyGroupMembership.objects.filter(user=invited_user, study_group=group).exists():
            return self.error_response("User is already a member.", status.HTTP_400_BAD_REQUEST)

        StudyGroupMembership.objects.create(user=invited_user, study_group=group, role='member')
        return self.success_response(f"Invited {invited_user.username} successfully.")


class StudyGroupMembershipViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """
    API endpoint for study group memberships
    """
    queryset = StudyGroupMembership.objects.all()
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['user', 'study_group', 'role']
    ordering_fields = ['joined_at']
    ordering = ['joined_at']

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return StudyGroupMembershipCreateUpdateSerializer
        return StudyGroupMembershipSerializer

    def get_permissions(self):
        """
        - Only admins can list all memberships
        - Only the group creator, admins, or members with admin/moderator role can manage memberships
        """
        if self.action == 'list':
            return [permissions.IsAuthenticated(), IsAdmin()]
        elif self.action in ['create', 'retrieve', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated()]
        return super().get_permissions()

    def perform_create(self, serializer):
        study_group = serializer.validated_data.get('study_group')
        user = self.request.user

        # Check if the user has permission to add members
        if not (user == study_group.creator or 
                user.is_admin() or 
                StudyGroupMembership.objects.filter(
                    user=user, 
                    study_group=study_group, 
                    role__in=['admin', 'moderator']
                ).exists()):
            self.permission_denied(self.request)

        serializer.save()

    def perform_update(self, serializer):
        instance = self.get_object()
        study_group = instance.study_group
        user = self.request.user

        # Check if the user has permission to update memberships
        if not (user == study_group.creator or 
                user.is_admin() or 
                StudyGroupMembership.objects.filter(
                    user=user, 
                    study_group=study_group, 
                    role='admin'
                ).exists()):
            self.permission_denied(self.request)

        # Don't allow changing the creator's role unless you're the creator or an admin
        if instance.user == study_group.creator and not (user == study_group.creator or user.is_admin()):
            self.permission_denied(self.request)

        serializer.save()

    def perform_destroy(self, instance):
        study_group = instance.study_group
        user = self.request.user

        # Check if the user has permission to remove members
        if not (user == study_group.creator or 
                user.is_admin() or 
                StudyGroupMembership.objects.filter(
                    user=user, 
                    study_group=study_group, 
                    role='admin'
                ).exists()):
            self.permission_denied(self.request)

        # Don't allow removing the creator
        if instance.user == study_group.creator:
            self.permission_denied(self.request)

        instance.delete()

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def my_groups(self, request):
        """
        List study groups the current user is a member of
        """
        memberships = StudyGroupMembership.objects.filter(user=request.user).select_related('study_group')
        page = self.paginate_queryset(memberships)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(memberships, many=True)
        return Response(serializer.data)


class StudyGroupPostViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """
    API endpoint for study group posts
    """
    queryset = StudyGroupPost.objects.all()
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_fields = ['study_group', 'author', 'is_pinned', 'is_announcement']
    ordering_fields = ['created_at', 'updated_at', 'title']
    ordering = ['-is_pinned', '-created_at']
    search_fields = ['title', 'content']

    def get_serializer_class(self):
        if self.action == 'list':
            return StudyGroupPostListSerializer
        elif self.action == 'retrieve':
            return StudyGroupPostDetailSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return StudyGroupPostCreateUpdateSerializer
        return StudyGroupPostListSerializer

    def get_permissions(self):
        """
        - Anyone can view posts in public study groups
        - Only members can view posts in private study groups
        - Only members can create posts
        - Only the author, group creator, admins, or moderators can update/delete posts
        """
        if self.action in ['list', 'retrieve']:
            return [permissions.AllowAny()]
        elif self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated()]
        return super().get_permissions()

    def get_queryset(self):
        """
        Filter out posts from private study groups unless the user is a member or admin
        Also filter out hidden posts unless the user is a moderator, admin, or the author
        """
        queryset = super().get_queryset()
        user = self.request.user

        if not user.is_authenticated:
            # For unauthenticated users, only show non-hidden posts from public groups
            return queryset.filter(
                study_group__is_private=False,
                is_hidden=False
            )

        if user.is_admin():
            # Admins can see all posts
            return queryset

        # Get the study groups where the user is a member
        user_groups = user.study_groups.values_list('id', flat=True)

        # For regular users, show:
        # 1. Non-hidden posts from public groups
        # 2. Non-hidden posts from private groups where they are a member
        # 3. Their own posts even if hidden
        return queryset.filter(
            (Q(study_group__is_private=False) & Q(is_hidden=False)) |
            (Q(study_group__id__in=user_groups) & Q(is_hidden=False)) |
            Q(author=user)
        )

    def perform_create(self, serializer):
        study_group = serializer.validated_data.get('study_group')
        user = self.request.user

        # Check if the user is a member of the study group
        if not StudyGroupMembership.objects.filter(user=user, study_group=study_group).exists():
            self.permission_denied(
                self.request,
                message="You must be a member of the study group to create posts."
            )

        serializer.save(author=user)

    def perform_update(self, serializer):
        instance = self.get_object()
        user = self.request.user
        study_group = instance.study_group

        # Check if user is author, creator, admin, or has admin/moderator role in the group
        if (user == instance.author or 
            user == study_group.creator or 
            user.is_admin() or 
            StudyGroupMembership.objects.filter(
                user=user, 
                study_group=study_group, 
                role__in=['admin', 'moderator']
            ).exists()):
            serializer.save()
        else:
            self.permission_denied(self.request)

    def perform_destroy(self, instance):
        user = self.request.user
        study_group = instance.study_group

        # Check if user is author, creator, admin, or has admin/moderator role in the group
        if (user == instance.author or 
            user == study_group.creator or 
            user.is_admin() or 
            StudyGroupMembership.objects.filter(
                user=user, 
                study_group=study_group, 
                role__in=['admin', 'moderator']
            ).exists()):
            instance.delete()
        else:
            self.permission_denied(self.request)


class StudyGroupCommentViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """
    API endpoint for study group comments
    """
    queryset = StudyGroupComment.objects.all()
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['post', 'author']
    ordering_fields = ['created_at']
    ordering = ['created_at']

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return StudyGroupCommentCreateUpdateSerializer
        return StudyGroupCommentSerializer

    def get_permissions(self):
        """
        - Anyone can view comments on posts they can see
        - Only members can create comments
        - Only the author, group creator, admins, or moderators can update/delete comments
        """
        if self.action in ['list', 'retrieve']:
            return [permissions.AllowAny()]
        elif self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated()]
        return super().get_permissions()

    def get_queryset(self):
        """
        Filter out comments on posts from private study groups unless the user is a member or admin
        Also filter out hidden comments unless the user is a moderator, admin, or the author
        """
        queryset = super().get_queryset()
        user = self.request.user

        if not user.is_authenticated:
            # For unauthenticated users, only show non-hidden comments on posts from public groups
            return queryset.filter(
                post__study_group__is_private=False,
                is_hidden=False
            )

        if user.is_admin():
            # Admins can see all comments
            return queryset

        # Get the study groups where the user is a member
        user_groups = user.study_groups.values_list('id', flat=True)

        # For regular users, show:
        # 1. Non-hidden comments on posts from public groups
        # 2. Non-hidden comments on posts from private groups where they are a member
        # 3. Their own comments even if hidden
        return queryset.filter(
            (Q(post__study_group__is_private=False) & Q(is_hidden=False)) |
            (Q(post__study_group__id__in=user_groups) & Q(is_hidden=False)) |
            Q(author=user)
        )

    def perform_create(self, serializer):
        post = serializer.validated_data.get('post')
        user = self.request.user
        study_group = post.study_group

        # Check if the user is a member of the study group
        if not StudyGroupMembership.objects.filter(user=user, study_group=study_group).exists():
            self.permission_denied(
                self.request,
                message="You must be a member of the study group to comment on posts."
            )

        serializer.save(author=user)

    def perform_update(self, serializer):
        instance = self.get_object()
        user = self.request.user
        study_group = instance.post.study_group

        # Check if user is author, creator, admin, or has admin/moderator role in the group
        if (user == instance.author or 
            user == study_group.creator or 
            user.is_admin() or 
            StudyGroupMembership.objects.filter(
                user=user, 
                study_group=study_group, 
                role__in=['admin', 'moderator']
            ).exists()):
            serializer.save()
        else:
            self.permission_denied(self.request)

    def perform_destroy(self, instance):
        user = self.request.user
        study_group = instance.post.study_group

        # Check if user is author, creator, admin, or has admin/moderator role in the group
        if (user == instance.author or 
            user == study_group.creator or 
            user.is_admin() or 
            StudyGroupMembership.objects.filter(
                user=user, 
                study_group=study_group, 
                role__in=['admin', 'moderator']
            ).exists()):
            instance.delete()
        else:
            self.permission_denied(self.request)


class StudyGroupResourceViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """
    API endpoint for study group resources
    """
    queryset = StudyGroupResource.objects.all()
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_fields = ['study_group', 'author', 'resource_type']
    ordering_fields = ['created_at', 'title']
    ordering = ['-created_at']
    search_fields = ['title', 'description', 'content']

    def get_serializer_class(self):
        if self.action == 'list':
            return StudyGroupResourceListSerializer
        elif self.action == 'retrieve':
            return StudyGroupResourceDetailSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return StudyGroupResourceCreateUpdateSerializer
        return StudyGroupResourceListSerializer

    def get_permissions(self):
        """
        - Anyone can view resources in public study groups
        - Only members can view resources in private study groups
        - Only members can create resources
        - Only the author, group creator, admins, or moderators can update/delete resources
        """
        if self.action in ['list', 'retrieve']:
            return [permissions.AllowAny()]
        elif self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated()]
        return super().get_permissions()

    def get_queryset(self):
        """
        Filter out resources from private study groups unless the user is a member or admin
        Also filter out hidden resources unless the user is a moderator, admin, or the author
        """
        queryset = super().get_queryset()
        user = self.request.user

        if not user.is_authenticated:
            # For unauthenticated users, only show non-hidden resources from public groups
            return queryset.filter(
                study_group__is_private=False,
                is_hidden=False
            )

        if user.is_admin():
            # Admins can see all resources
            return queryset

        # Get the study groups where the user is a member
        user_groups = user.study_groups.values_list('id', flat=True)

        # For regular users, show:
        # 1. Non-hidden resources from public groups
        # 2. Non-hidden resources from private groups where they are a member
        # 3. Their own resources even if hidden
        return queryset.filter(
            (Q(study_group__is_private=False) & Q(is_hidden=False)) |
            (Q(study_group__id__in=user_groups) & Q(is_hidden=False)) |
            Q(author=user)
        )

    def perform_create(self, serializer):
        study_group = serializer.validated_data.get('study_group')
        user = self.request.user

        # Check if the user is a member of the study group
        if not StudyGroupMembership.objects.filter(user=user, study_group=study_group).exists():
            self.permission_denied(
                self.request,
                message="You must be a member of the study group to share resources."
            )

        serializer.save(author=user)

    def perform_update(self, serializer):
        instance = self.get_object()
        user = self.request.user
        study_group = instance.study_group

        # Check if user is author, creator, admin, or has admin/moderator role in the group
        if (user == instance.author or 
            user == study_group.creator or 
            user.is_admin() or 
            StudyGroupMembership.objects.filter(
                user=user, 
                study_group=study_group, 
                role__in=['admin', 'moderator']
            ).exists()):
            serializer.save()
        else:
            self.permission_denied(self.request)

    def perform_destroy(self, instance):
        user = self.request.user
        study_group = instance.study_group

        # Check if user is author, creator, admin, or has admin/moderator role in the group
        if (user == instance.author or 
            user == study_group.creator or 
            user.is_admin() or 
            StudyGroupMembership.objects.filter(
                user=user, 
                study_group=study_group, 
                role__in=['admin', 'moderator']
            ).exists()):
            instance.delete()
        else:
            self.permission_denied(self.request)


class StudyGroupEventViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """
    API endpoint for study group events
    """
    queryset = StudyGroupEvent.objects.all()
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_fields = ['study_group', 'creator', 'event_type', 'is_online', 'is_cancelled']
    ordering_fields = ['start_time', 'created_at', 'title']
    ordering = ['start_time']
    search_fields = ['title', 'description', 'location']

    def get_serializer_class(self):
        if self.action == 'list':
            return StudyGroupEventListSerializer
        elif self.action == 'retrieve':
            return StudyGroupEventDetailSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return StudyGroupEventCreateUpdateSerializer
        return StudyGroupEventListSerializer

    def get_permissions(self):
        """
        - Anyone can view events in public study groups
        - Only members can view events in private study groups
        - Only members can create events
        - Only the creator, group creator, admins, or moderators can update/delete events
        """
        if self.action in ['list', 'retrieve']:
            return [permissions.AllowAny()]
        elif self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated()]
        return super().get_permissions()

    def get_queryset(self):
        """
        Filter out events from private study groups unless the user is a member or admin
        """
        queryset = super().get_queryset()
        user = self.request.user

        if not user.is_authenticated:
            # For unauthenticated users, only show events from public groups
            return queryset.filter(study_group__is_private=False)

        if user.is_admin():
            # Admins can see all events
            return queryset

        # Get the study groups where the user is a member
        user_groups = user.study_groups.values_list('id', flat=True)

        # For regular users, show:
        # 1. Events from public groups
        # 2. Events from private groups where they are a member
        return queryset.filter(
            Q(study_group__is_private=False) |
            Q(study_group__id__in=user_groups)
        )

    def perform_create(self, serializer):
        study_group = serializer.validated_data.get('study_group')
        user = self.request.user

        # Check if the user is a member of the study group
        if not StudyGroupMembership.objects.filter(user=user, study_group=study_group).exists():
            self.permission_denied(
                self.request,
                message="You must be a member of the study group to create events."
            )

        serializer.save(creator=user)

    def perform_update(self, serializer):
        instance = self.get_object()
        user = self.request.user
        study_group = instance.study_group

        # Check if user is creator, group creator, admin, or has admin/moderator role in the group
        if (user == instance.creator or 
            user == study_group.creator or 
            user.is_admin() or 
            StudyGroupMembership.objects.filter(
                user=user, 
                study_group=study_group, 
                role__in=['admin', 'moderator']
            ).exists()):
            serializer.save()
        else:
            self.permission_denied(self.request)

    def perform_destroy(self, instance):
        user = self.request.user
        study_group = instance.study_group

        # Check if user is creator, group creator, admin, or has admin/moderator role in the group
        if (user == instance.creator or 
            user == study_group.creator or 
            user.is_admin() or 
            StudyGroupMembership.objects.filter(
                user=user, 
                study_group=study_group, 
                role__in=['admin', 'moderator']
            ).exists()):
            instance.delete()
        else:
            self.permission_denied(self.request)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def attend(self, request, pk=None):
        """
        Indicate attendance for an event
        """
        event = self.get_object()
        user = request.user
        study_group = event.study_group

        # Check if the user is a member of the study group
        if not StudyGroupMembership.objects.filter(user=user, study_group=study_group).exists():
            return self.error_response(
                message="You must be a member of the study group to attend events.",
                status_code=status.HTTP_403_FORBIDDEN
            )

        # Get attendance status and notes from request
        status_value = request.data.get('status', 'attending')
        notes = request.data.get('notes', '')

        # Check if the user already has an attendance record
        attendee, created = StudyGroupEventAttendee.objects.update_or_create(
            event=event,
            user=user,
            defaults={
                'status': status_value,
                'notes': notes
            }
        )

        return self.success_response(
            message=f"Successfully updated attendance status to {attendee.get_status_display()}",
            data=StudyGroupEventAttendeeSerializer(attendee).data
        )


class StudyGroupEventAttendeeViewSet(APIResponseMixin, viewsets.ModelViewSet):
    """
    API endpoint for study group event attendees
    """
    queryset = StudyGroupEventAttendee.objects.all()
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['event', 'user', 'status']
    ordering_fields = ['response_time']
    ordering = ['response_time']

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return StudyGroupEventAttendeeCreateUpdateSerializer
        return StudyGroupEventAttendeeSerializer

    def get_permissions(self):
        """
        - Anyone can view attendees for events they can see
        - Only members can create/update their own attendance
        - Only the event creator, group creator, admins, or moderators can delete attendance records
        """
        if self.action in ['list', 'retrieve']:
            return [permissions.AllowAny()]
        elif self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated()]
        return super().get_permissions()

    def get_queryset(self):
        """
        Filter out attendees for events from private study groups unless the user is a member or admin
        """
        queryset = super().get_queryset()
        user = self.request.user

        if not user.is_authenticated:
            # For unauthenticated users, only show attendees for events from public groups
            return queryset.filter(event__study_group__is_private=False)

        if user.is_admin():
            # Admins can see all attendees
            return queryset

        # Get the study groups where the user is a member
        user_groups = user.study_groups.values_list('id', flat=True)

        # For regular users, show:
        # 1. Attendees for events from public groups
        # 2. Attendees for events from private groups where they are a member
        return queryset.filter(
            Q(event__study_group__is_private=False) |
            Q(event__study_group__id__in=user_groups)
        )

    def perform_create(self, serializer):
        event = serializer.validated_data.get('event')
        user = self.request.user
        study_group = event.study_group

        # Check if the user is a member of the study group
        if not StudyGroupMembership.objects.filter(user=user, study_group=study_group).exists():
            self.permission_denied(
                self.request,
                message="You must be a member of the study group to attend events."
            )

        # Users can only create attendance records for themselves
        serializer.save(user=user)

    def perform_update(self, serializer):
        instance = self.get_object()
        user = self.request.user
        study_group = instance.event.study_group

        # Users can only update their own attendance records
        if user != instance.user and not (
            user == study_group.creator or 
            user.is_admin() or 
            StudyGroupMembership.objects.filter(
                user=user, 
                study_group=study_group, 
                role__in=['admin', 'moderator']
            ).exists()
        ):
            self.permission_denied(self.request)

        serializer.save()

    def perform_destroy(self, instance):
        user = self.request.user
        study_group = instance.event.study_group

        # Check if user is the attendee, event creator, group creator, admin, or has admin/moderator role
        if (user == instance.user or 
            user == instance.event.creator or 
            user == study_group.creator or 
            user.is_admin() or 
            StudyGroupMembership.objects.filter(
                user=user, 
                study_group=study_group, 
                role__in=['admin', 'moderator']
            ).exists()):
            instance.delete()
        else:
            self.permission_denied(self.request)

from rest_framework import viewsets, permissions, filters
from .models import DiscussionBoard, Topic, Post
from .serializers import DiscussionBoardSerializer, TopicSerializer, PostSerializer

class DiscussionBoardViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = DiscussionBoard.objects.all()
    serializer_class = DiscussionBoardSerializer

class TopicViewSet(viewsets.ModelViewSet):
    serializer_class = TopicSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['title']

    def get_queryset(self):
        board_id = self.kwargs.get('board_pk')
        qs = Topic.objects.all()
        if board_id:
            qs = qs.filter(board_id=board_id)
        # Always order pinned topics on top, then by creation date (descending)
        qs = qs.order_by('-pinned', '-created_at')
        return qs

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

class IsModerator(permissions.BasePermission):
    def has_permission(self, request, view):
        return hasattr(request.user, "userprofile") and request.user.userprofile.is_moderator

class PostViewSet(viewsets.ModelViewSet):
    serializer_class = PostSerializer

    def get_queryset(self):
        topic_id = self.kwargs.get('topic_pk')
        qs = Post.objects.all()
        if topic_id:
            qs = qs.filter(topic_id=topic_id)
        return qs

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            # Allow authors or moderators to edit/delete
            post = self.get_object() if self.request.method != 'POST' else None
            if post and post.created_by == self.request.user:
                return [permissions.IsAuthenticated()]
            return [IsModerator()]
        elif self.action in ['flag']:
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    @action(detail=True, methods=['post'])
    def flag(self, request, pk=None):
        post = self.get_object()
        reason = request.data.get('reason', 'Inappropriate content')
        FlaggedPost.objects.create(post=post, flagged_by=request.user, reason=reason)
        return Response({'status': 'flagged'})

    # Moderators can view flagged posts
    @action(detail=False, methods=['get'], permission_classes=[IsModerator])
    def flagged(self, request):
        flagged = FlaggedPost.objects.all()
        serializer = FlaggedPostSerializer(flagged, many=True)
        return Response(serializer.data)

