from django.conf import settings
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import User
from django.contrib.auth.password_validation import validate_password as django_validate_password
import requests


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)
    profile_url = serializers.SerializerMethodField(read_only=True)
    detailed_profile_url = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'role', 'firstname', 'lastname', 'bio', 'profile_picture',
                  'nickname', 'profile_url', 'detailed_profile_url']
        extra_kwargs = {
            'password': {'write_only': True},
            'id': {'read_only': True}
        }

    def get_profile_url(self, obj):
        """Get the URL for the user's profile."""
        return f"/api/users/profile/{obj.id}/"

    def get_detailed_profile_url(self, obj):
        """Get the URL for the user's detailed profile."""
        return f"/api/users/profile/{obj.id}/detailed/"

    def create(self, validated_data):
        # Extract encrypted fields
        firstname = validated_data.pop('firstname', None)
        lastname = validated_data.pop('lastname', None)
        bio = validated_data.pop('bio', None)

        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),  # Handle optional fields
            password=validated_data['password'],
            is_active=True,
        )

        # Set encrypted fields using property setters
        if firstname is not None:
            user.firstname = firstname
        if lastname is not None:
            user.lastname = lastname
        if bio is not None:
            user.bio = bio

        # Set the user's role
        user.role = validated_data.get('role', User.VISITOR)

        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        if password:
            instance.set_password(password)

        # Handle encrypted fields properly
        if 'bio' in validated_data:
            instance.bio = validated_data.pop('bio')
        if 'firstname' in validated_data:
            instance.firstname = validated_data.pop('firstname')
        if 'lastname' in validated_data:
            instance.lastname = validated_data.pop('lastname')

        # Update remaining fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()
        return instance


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        data.update({
            'username': self.user.username,
            'email': self.user.email,
            'id': self.user.id,
            'mfa_enabled': self.user.mfa_enabled,
            'mfa_method': self.user.mfa_method,
            'role': self.user.role,
            'is_admin': self.user.is_admin()
        })
        return data

class UserRegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=100, required=True)
    email = serializers.EmailField(required=True)
    password = serializers.CharField(min_length=8, write_only=True, required=True)
    role = serializers.ChoiceField(choices=User.ROLE_CHOICES, default=User.VISITOR)
    nickname = serializers.CharField(max_length=100, required=False, allow_blank=True)
    firstname = serializers.CharField(max_length=150, required=False, allow_blank=True)
    lastname = serializers.CharField(max_length=150, required=False, allow_blank=True)
    bio = serializers.CharField(max_length=500, required=False, allow_blank=True)
    institution = serializers.CharField(max_length=255, required=False, allow_blank=True)
    profile_picture = serializers.ImageField(required=False, allow_null=True)
    terms_accepted = serializers.BooleanField(required=True)
    privacy_accepted = serializers.BooleanField(required=True)
    is_active = serializers.BooleanField(required=False, default=True)
    is_verified = serializers.BooleanField(required=False, default=False)
    is_staff = serializers.BooleanField(required=False, default=False)
    is_superuser = serializers.BooleanField(required=False, default=False)

    # Read-only fields
    token = serializers.CharField(max_length=255, read_only=True)
    message = serializers.CharField(max_length=255, read_only=True)
    meta = serializers.JSONField(read_only=True)
    date_joined = serializers.DateTimeField(read_only=True)
    last_login = serializers.DateTimeField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
        )

        user.nickname = validated_data.get('nickname', '')
        user.firstname = validated_data.get('firstname', '')
        user.lastname = validated_data.get('lastname', '')
        user.bio = validated_data.get('bio', '')
        user.institution = validated_data.get('institution', '')
        user.profile_picture = validated_data.get('profile_picture')
        user.terms_accepted = validated_data['terms_accepted']
        user.privacy_accepted = validated_data['privacy_accepted']
        user.role = validated_data.get('role', User.VISITOR)

        # User flags
        user.is_active = validated_data.get('is_active', True)
        user.is_verified = validated_data.get('is_verified', False)
        user.is_staff = validated_data.get('is_staff', False)
        user.is_superuser = validated_data.get('is_superuser', False)

        user.save()
        return user

    def update(self, instance, validated_data):
        if 'password' in validated_data:
            instance.set_password(validated_data.pop('password'))

        for field in ['bio', 'firstname', 'lastname']:
            if field in validated_data:
                setattr(instance, field, validated_data.pop(field))

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()
        return instance

    def validate_username(self, value):
        if User.objects.exclude(pk=getattr(self.instance, 'pk', None)).filter(username=value).exists():
            raise serializers.ValidationError("Username already exists.")
        return value

    def validate_email(self, value):
        if User.objects.exclude(pk=getattr(self.instance, 'pk', None)).filter(email=value).exists():
            raise serializers.ValidationError("Email already exists.")
        return value

    def validate_password(self, value):
        """
        Use Django's built-in password validators for strong password enforcement.
        """
        try:
            django_validate_password(value)
        except serializers.ValidationError as e:
            raise serializers.ValidationError(e.messages)
        return value

    def validate_nickname(self, value):
        if value and len(value) < 3:
            raise serializers.ValidationError("Nickname must be at least 3 characters long.")
        return value

    def validate_bio(self, value):
        if value and len(value) > 500:
            raise serializers.ValidationError("Bio must be less than 500 characters.")
        return value

    def validate_profile_picture(self, value):
        if value and value.size > 1048576:
            raise serializers.ValidationError("Profile picture size must be less than 1MB.")
        return value

    def validate_role(self, value):
        if value not in [choice[0] for choice in User.ROLE_CHOICES]:
            raise serializers.ValidationError(f"Invalid role: {value}.")

        # Check if user is trying to register as admin
        if value == User.ADMIN:
            # Check if an admin already exists
            if User.objects.filter(role=User.ADMIN).exists():
                raise serializers.ValidationError("Only one admin is allowed for this project.")

        return value

    def validate_terms_accepted(self, value):
        if not value:
            raise serializers.ValidationError("You must accept the Terms and Conditions to register.")
        return value

    def validate_privacy_accepted(self, value):
        if not value:
            raise serializers.ValidationError("You must accept the Privacy Policy to register.")
        return value

    def validate(self, data):
        # Remove reCAPTCHA validation logic
        return data


class UserProfileSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'password', 'firstname', 'lastname', 'nickname', 'bio', 'profile_picture',
            'institution', 'role', 'is_active', 'is_verified', 'is_staff', 'is_superuser', 'date_joined', 'last_login',
            'created_at', 'updated_at', 'profile_completion_percentage', 'profile_completion_checked_at',
            'profile_incomplete_fields'
        ]
        read_only_fields = [
            'id', 'date_joined', 'last_login', 'created_at', 'updated_at',
            'profile_completion_percentage', 'profile_completion_checked_at', 'profile_incomplete_fields'
        ]
        extra_kwargs = {
            'id': {'read_only': True},
            'password': {'write_only': True}
        }


class DetailedUserProfileSerializer(UserProfileSerializer):
    """
    Serializer for detailed user profiles.
    Extends UserProfileSerializer to include additional information.
    """
    has_active_subscription = serializers.BooleanField(read_only=True)
    subscription_plan = serializers.SerializerMethodField(read_only=True)
    subscription_status = serializers.SerializerMethodField(read_only=True)
    chat_messages_used = serializers.IntegerField(read_only=True)
    chat_messages_limit = serializers.SerializerMethodField(read_only=True)
    mfa_enabled = serializers.BooleanField(read_only=True)
    mfa_method = serializers.CharField(read_only=True)

    class Meta(UserProfileSerializer.Meta):
        fields = UserProfileSerializer.Meta.fields + [
            'has_active_subscription', 'subscription_plan', 'subscription_status', 'chat_messages_used', 
            'chat_messages_limit', 'mfa_enabled', 'mfa_method'
        ]
        read_only_fields = UserProfileSerializer.Meta.read_only_fields + [
            'has_active_subscription', 'subscription_plan', 'subscription_status', 'chat_messages_used', 
            'chat_messages_limit', 'mfa_enabled', 'mfa_method'
        ]

    def get_subscription_status(self, obj):
        """Get the user's current subscription status."""
        from subscriptions.models import Subscription

        # First try to get an active subscription
        subscription = obj.get_active_subscription()
        if subscription:
            # Return the status and a human-readable display name
            return {
                'status': subscription.status,
                'display_name': dict(Subscription.STATUS_CHOICES).get(subscription.status, subscription.status),
                'is_active': subscription.is_active
            }

        # If no active subscription, try to get the most recent subscription of any status
        try:
            subscription = Subscription.objects.filter(
                user=obj
            ).latest('created_at')

            return {
                'status': subscription.status,
                'display_name': dict(Subscription.STATUS_CHOICES).get(subscription.status, subscription.status),
                'is_active': subscription.is_active
            }
        except Subscription.DoesNotExist:
            # If no subscription at all, return none
            return {
                'status': 'none',
                'display_name': 'No Subscription',
                'is_active': False
            }

    def get_subscription_plan(self, obj):
        """Get the user's current subscription plan name."""
        plan = obj.get_subscription_plan()
        if plan:
            return {
                'name': plan.name,
                'slug': plan.slug,
                'description': plan.description,
                'price': str(plan.price),
                'currency': plan.currency,
                'interval': plan.interval,
                'features': plan.features
            }
        return None

    def get_chat_messages_limit(self, obj):
        """Get the user's chat message limit based on their subscription plan."""
        plan = obj.get_subscription_plan()
        if plan:
            return plan.chat_messages_limit

        # Default free limit
        free_limit = 10
        if hasattr(settings, 'SUBSCRIPTION_PLANS') and 'free' in settings.SUBSCRIPTION_PLANS:
            free_limit = settings.SUBSCRIPTION_PLANS['free'].get('chat_messages_limit', 10)

        return free_limit

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        user = User(**validated_data)

        if password:
            user.set_password(password)

        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)

        if password:
            instance.set_password(password)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()
        return instance

    def validate_username(self, value):
        if User.objects.exclude(pk=getattr(self.instance, 'pk', None)).filter(username=value).exists():
            raise serializers.ValidationError("Username already exists.")
        return value

    def validate_firstname(self, value):
        if value and User.objects.exclude(pk=getattr(self.instance, 'pk', None)).filter(firstname=value).exists():
            raise serializers.ValidationError("Firstname already exists.")
        return value

    def validate_email(self, value):
        if User.objects.exclude(pk=getattr(self.instance, 'pk', None)).filter(email=value).exists():
            raise serializers.ValidationError("Email already exists.")
        return value

    def validate_nickname(self, value):
        if value and len(value) < 3:
            raise serializers.ValidationError("Nickname must be at least 3 characters long.")
        return value

    def validate_bio(self, value):
        if value and len(value) > 500:
            raise serializers.ValidationError("Bio must be less than 500 characters.")
        return value

    def validate_profile_picture(self, value):
        if value and value.size > 1024 * 1024:
            raise serializers.ValidationError("Profile picture size must be less than 1MB.")
        return value

    def validate_role(self, value):
        valid_roles = dict(User.ROLE_CHOICES).keys()
        if value not in valid_roles:
            raise serializers.ValidationError(
                f"Invalid role: {value}. Must be one of: {', '.join(valid_roles)}"
            )

        # Check if user is trying to set role to admin
        if value == User.ADMIN:
            # If this is an existing user, check if they're already an admin
            if self.instance and self.instance.role == User.ADMIN:
                # Allow existing admin to keep their role
                return value

            # Check if another admin already exists
            if User.objects.filter(role=User.ADMIN).exists():
                raise serializers.ValidationError("Only one admin is allowed for this project.")

        return value


class SocialLoginSerializer(serializers.Serializer):
    """
    Serializer for social login views.
    This serializer is used by all social login views (Google, Facebook, GitHub).
    """
    access_token = serializers.CharField(required=True)
    code = serializers.CharField(required=False, allow_blank=True)


class GoogleLoginSerializer(SocialLoginSerializer):
    """
    Serializer for Google OAuth2 login.
    """
    pass


class FacebookLoginSerializer(SocialLoginSerializer):
    """
    Serializer for Facebook OAuth2 login.
    """
    pass


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)


class PasswordResetConfirmSerializer(serializers.Serializer):
    password = serializers.CharField(required=True, min_length=8, write_only=True)
    re_password = serializers.CharField(required=True, min_length=8, write_only=True)

    def validate(self, data):
        """
        Validate that both passwords match and meet requirements.
        """
        if data['password'] != data['re_password']:
            raise serializers.ValidationError({"re_password": "Passwords do not match."})
            
        # Check password length
        if len(data['password']) < 8:
            raise serializers.ValidationError({"password": "Password must be at least 8 characters long."})
        
        # Check for at least one uppercase letter
        if not any(char.isupper() for char in data['password']):
            raise serializers.ValidationError({"password": "Password must contain at least one uppercase letter."})
            
        # Check for at least one digit
        if not any(char.isdigit() for char in data['password']):
            raise serializers.ValidationError({"password": "Password must contain at least one number."})
            
        # Check for at least one special character
        special_chars = "!@#$%^&*()-_=+[]{}|;:,.<>/?"
        if not any(char in special_chars for char in data['password']):
            raise serializers.ValidationError({
                "password": f"Password must contain at least one special character ({special_chars})"
            })
            
        return data
