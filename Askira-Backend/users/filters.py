import django_filters
from django.db.models import Q
from .models import User
from subscriptions.models import Subscription, Plan


class UserFilter(django_filters.FilterSet):
    """
    Filter class for User model.

    Note: Since email, first_name, last_name, and bio are encrypted fields,
    filtering on these fields directly won't work as expected.
    Instead, we filter on the username, nickname, and other non-encrypted fields.
    """
    username = django_filters.CharFilter(lookup_expr='icontains')
    nickname = django_filters.CharFilter(lookup_expr='icontains')
    is_active = django_filters.BooleanFilter()
    is_verified = django_filters.BooleanFilter()
    is_staff = django_filters.BooleanFilter()
    role = django_filters.ChoiceFilter(choices=User.ROLE_CHOICES)
    created_at_after = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_at_before = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')
    updated_at_after = django_filters.DateTimeFilter(field_name='updated_at', lookup_expr='gte')
    updated_at_before = django_filters.DateTimeFilter(field_name='updated_at', lookup_expr='lte')

    # New filters for Name, Email, Plan, and Status
    name = django_filters.CharFilter(method='filter_by_name')
    email = django_filters.CharFilter(method='filter_by_email')
    plan = django_filters.CharFilter(method='filter_by_plan')
    status = django_filters.CharFilter(method='filter_by_status')

    def filter_by_name(self, queryset, name, value):
        """
        Filter users by name (first_name or last_name).
        Since these are encrypted fields, we need to filter in Python.
        This is not efficient for large datasets.
        """
        if not value:
            return queryset

        # Get all users and filter in Python
        filtered_users = []
        for user in queryset:
            first_name = user.first_name.lower() if user.first_name else ""
            last_name = user.last_name.lower() if user.last_name else ""
            if value.lower() in first_name or value.lower() in last_name:
                filtered_users.append(user.id)

        return queryset.filter(id__in=filtered_users)

    def filter_by_email(self, queryset, name, value):
        """
        Filter users by email.
        Since email is an encrypted field, we need to filter in Python.
        This is not efficient for large datasets.
        """
        if not value:
            return queryset

        # Get all users and filter in Python
        filtered_users = []
        for user in queryset:
            email = user.email_decrypted.lower() if hasattr(user, 'email_decrypted') else user.email.lower()
            if value.lower() in email:
                filtered_users.append(user.id)

        return queryset.filter(id__in=filtered_users)

    def filter_by_plan(self, queryset, name, value):
        """
        Filter users by subscription plan.
        """
        if not value:
            return queryset

        # Find users with the specified plan
        plan_users = Subscription.objects.filter(
            plan__name__icontains=value,
            status='active'
        ).values_list('user_id', flat=True)

        return queryset.filter(id__in=plan_users)

    def filter_by_status(self, queryset, name, value):
        """
        Filter users by status (active/inactive).
        """
        if not value:
            return queryset

        if value.lower() in ['active', 'true', '1', 'yes']:
            return queryset.filter(is_active=True)
        elif value.lower() in ['inactive', 'false', '0', 'no']:
            return queryset.filter(is_active=False)

        return queryset

    class Meta:
        model = User
        fields = [
            'username',
            'nickname',
            'role',
            'is_active',
            'is_verified',
            'is_staff',
            'created_at',
            'updated_at',
            'name',
            'email',
            'plan',
            'status',
        ]
