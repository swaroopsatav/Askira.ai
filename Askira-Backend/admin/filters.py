import django_filters
from users.models import User


class AdminUserFilter(django_filters.FilterSet):
    """
    Filter class for User model in admin views. 
    Provides more comprehensive filtering options for admin users.
    """
    username = django_filters.CharFilter(lookup_expr='icontains')
    nickname = django_filters.CharFilter(lookup_expr='icontains')
    is_active = django_filters.BooleanFilter()
    is_verified = django_filters.BooleanFilter()
    is_staff = django_filters.BooleanFilter()
    is_superuser = django_filters.BooleanFilter()
    created_at_after = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_at_before = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')
    updated_at_after = django_filters.DateTimeFilter(field_name='updated_at', lookup_expr='gte')
    updated_at_before = django_filters.DateTimeFilter(field_name='updated_at', lookup_expr='lte')
    last_login_after = django_filters.DateTimeFilter(field_name='last_login', lookup_expr='gte')
    last_login_before = django_filters.DateTimeFilter(field_name='last_login', lookup_expr='lte')

    class Meta:
        model = User
        fields = [
            'username',
            'nickname',
            'is_active',
            'is_verified',
            'is_staff',
            'is_superuser',
            'created_at',
            'updated_at',
            'last_login',
        ]
