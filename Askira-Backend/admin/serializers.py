from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.exceptions import AuthenticationFailed
from users.models import User
from .models import StaticPage


class StaticPageSerializer(serializers.ModelSerializer):
    """
    Serializer for StaticPage model in admin interface.
    """
    class Meta:
        model = StaticPage
        fields = ['id', 'title', 'slug', 'content', 'is_published', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class AdminUserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model in admin interface.
    Provides full access to user fields for admin operations.
    """
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'password', 'first_name', 'last_name', 
            'nickname', 'bio', 'is_active', 'is_verified', 'is_staff', 
            'is_superuser', 'date_joined', 'last_login', 'role',
            'profile_picture', 'mfa_enabled'
        ]
        read_only_fields = ['id', 'date_joined', 'last_login']

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        user = User.objects.create(**validated_data)
        if password:
            user.set_password(password)
            user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class AdminTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Custom token serializer for admin authentication.
    Only users with the admin role can obtain tokens through this serializer.
    """

    def validate(self, attrs):
        # First validate credentials using the parent class
        data = super().validate(attrs)

        # Check if the user has the admin role
        if not self.user.is_admin():
            raise AuthenticationFailed(
                'Invalid credentials for admin access.',
                code='invalid_admin_credentials'
            )

        # Add additional user information to the token response
        data.update({
            'username': self.user.username,
            'email': self.user.email,
            'id': self.user.id,
            'role': self.user.role,
            'is_admin': self.user.is_admin(),
            'mfa_enabled': self.user.mfa_enabled,
            'mfa_method': self.user.mfa_method
        })

        return data
