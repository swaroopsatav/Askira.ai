from rest_framework import generics, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.response import Response
from ..models import User
from ..serializers import UserSerializer
from ..filters import UserFilter
from ..pagination import StandardResultsSetPagination


class UserListView(generics.ListAPIView):
    """
    API view to retrieve a list of users.

    This view supports:
    - Pagination
    - Filtering by username, nickname, role, etc.
    - Searching by username or nickname
    - Ordering by various fields

    Only admin users can access this view.
    """
    queryset = User.objects.all().order_by('username')
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAdminUser]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = UserFilter
    search_fields = ['username', 'nickname']
    ordering_fields = ['username', 'nickname', 'created_at', 'updated_at', 'role', 'is_active', 'is_verified']
    ordering = ['username']
