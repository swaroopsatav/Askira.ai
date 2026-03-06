from django.contrib.auth.models import AbstractUser, Group
from django.db import models
from django.db.models.signals import post_save
from django.dispatch.dispatcher import receiver
from django.utils import timezone
from django.conf import settings
from django.core.cache import cache
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)

# Dummy functions for encrypt/decrypt if utils is not available
def encrypt(value):
    return value

def decrypt(value):
    return value

class User(AbstractUser):
    # Role choices
    VISITOR = 'visitor'
    STUDENT = 'student'
    ADMIN = 'admin'

    ROLE_CHOICES = [
        (VISITOR, 'Visitor'),
        (STUDENT, 'Student'),
        (ADMIN, 'Admin'),
    ]

    email = models.EmailField(unique=True, blank=False, null=False,
                              default='askira@gmail.com')  # Email is required and must be unique
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=VISITOR, db_index=True)
    firstname = models.CharField(max_length=100, blank=True, null=True)
    lastname = models.CharField(max_length=100, blank=True, null=True)
    # These are your encrypted fields
    email_encrypted = models.TextField(blank=False, null=True)
    first_name_encrypted = models.TextField(blank=True, null=True)
    last_name_encrypted = models.TextField(blank=True, null=True)
    bio_encrypted = models.TextField(blank=True, null=True)
    profile_picture = models.ImageField(upload_to="profile_pics/", blank=True, null=True)
    is_active = models.BooleanField(default=True, db_index=True)
    is_verified = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    nickname = models.CharField(max_length=100, blank=True, null=True)
    date_joined = models.DateTimeField(auto_now_add=True, db_index=True)
    institution = models.CharField(max_length=255, blank=True, null=True,
                                  help_text="School or institution name for student users")
    terms_accepted = models.BooleanField(default=False,
                                         help_text="Indicates whether the user has accepted the Terms and Conditions")
    privacy_accepted = models.BooleanField(default=False,
                                          help_text="Indicates whether the user has accepted the Privacy Policy")

    # Profile completion tracking fields
    profile_completion_percentage = models.FloatField(default=0, help_text="Percentage of profile completion")
    profile_completion_checked_at = models.DateTimeField(null=True, blank=True,
                                                         help_text="When the profile completion was last checked")
    profile_incomplete_fields = models.JSONField(default=list, blank=True, null=True,
                                                 help_text="List of incomplete profile fields")

    # Subscription-related fields
    chat_messages_used = models.IntegerField(default=0, help_text="Number of chat messages used in the current period")
    daily_chat_messages_used = models.IntegerField(default=0, help_text="Number of chat messages used today")
    last_chat_date = models.DateField(null=True, blank=True, help_text="Date when the last chat message was sent")

    # Payment-related fields
    stripe_customer_id = models.CharField(max_length=255, blank=True, null=True,
                                         help_text="Stripe customer ID for payment processing")

    # MFA-related fields
    mfa_enabled = models.BooleanField(default=False,
                                      help_text="Indicates whether Multi-Factor Authentication is enabled for this user")
    mfa_secret = models.CharField(max_length=255, blank=True, null=True, help_text="Secret key for TOTP-based MFA")
    mfa_backup_codes = models.JSONField(default=list, blank=True, null=True, help_text="Backup codes for MFA recovery")
    mfa_last_used = models.DateTimeField(blank=True, null=True, help_text="When MFA was last used successfully")
    mfa_method = models.CharField(
        max_length=20,
        choices=[
            ('totp', 'Time-based One-Time Password'),
            ('email', 'Email One-Time Password'),
            ('sms', 'SMS One-Time Password'),
        ],
        default='totp',
        blank=True,
        null=True,
        help_text="The MFA method used by this user"
    )

    # Password security fields
    password_changed_at = models.DateTimeField(blank=True, null=True,
                                              help_text="When the password was last changed")
    password_expiry_days = models.IntegerField(default=90,
                                              help_text="Number of days after which password expires")
    password_history = models.JSONField(default=list, blank=True, null=True,
                                       help_text="History of previous password hashes")

    groups = models.ManyToManyField(
        "auth.Group",
        related_name="%(app_label)s_%(class)s_related",
        blank=True,
    )
    user_permissions = models.ManyToManyField(
        "auth.Permission",
        related_name="%(app_label)s_%(class)s_related",
        blank=True,
    )

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email"]

    def save(self, *args, **kwargs):
        # Ensure email is provided
        if not self.email:
            raise ValueError("Email is required")

        # Encrypt the email before saving
        if self.email:
            self.email_encrypted = encrypt(self.email)

        # Check if this is a new user or password has changed
        if self.pk is None:
            # New user, set password_changed_at
            self.password_changed_at = timezone.now()
        else:
            # Existing user, check if password has changed
            try:
                old_user = User.objects.get(pk=self.pk)
                if old_user.password != self.password:
                    # Password has changed, update password_changed_at
                    self.password_changed_at = timezone.now()

                    # Store the old password hash in password_history (limit to last 5)
                    if old_user.password:
                        history = self.password_history or []
                        history.append(old_user.password)
                        # Keep only the last 5 passwords
                        self.password_history = history[-5:]
            except User.DoesNotExist:
                # User doesn't exist yet, this is a new user
                self.password_changed_at = timezone.now()

        super().save(*args, **kwargs)

    @property
    def first_name(self):
        return decrypt(self.first_name_encrypted) if self.first_name_encrypted else ""

    @first_name.setter
    def first_name(self, value):
        if value:
            self.first_name_encrypted = encrypt(value)
        else:
            self.first_name_encrypted = None

    @property
    def last_name(self):
        return decrypt(self.last_name_encrypted) if self.last_name_encrypted else ""

    @last_name.setter
    def last_name(self, value):
        if value:
            self.last_name_encrypted = encrypt(value)
        else:
            self.last_name_encrypted = None

    @property
    def bio(self):
        return decrypt(self.bio_encrypted) if self.bio_encrypted else ""

    @bio.setter
    def bio(self, value):
        if value:
            self.bio_encrypted = encrypt(value)
        else:
            self.bio_encrypted = None

    @property
    def email_decrypted(self):
        return decrypt(self.email_encrypted) if self.email_encrypted else ""

    @email_decrypted.setter
    def email_decrypted(self, value):
        # Ensure value is not None or empty
        if not value:
            raise ValueError("Email is required")
        self.email = value
        self.email_encrypted = encrypt(value)

    def __str__(self):
        if self.nickname:
            return f"{self.username} ({self.nickname})"
        return self.username

    def set_role(self, role):
        """Set user role and update group membership accordingly"""
        if role not in dict(self.ROLE_CHOICES).keys():
            raise ValueError(f"Invalid role: {role}")
        self.role = role
        self.save()

    def is_visitor(self):
        """Check if user has Visitor role"""
        return self.role == self.VISITOR

    def is_student(self):
        """Check if user has Student role"""
        return self.role == self.STUDENT

    def is_admin(self):
        """Check if user has Admin role"""
        return self.role == self.ADMIN

    def get_active_ban(self):
        """
        Check if the user has an active ban.

        Returns:
            UserBan object if the user has an active ban, None otherwise
        """
        from forum.models import UserBan
        from django.utils import timezone

        # Check for active bans that are either permanent (end_date=None) or not yet expired
        active_ban = UserBan.objects.filter(
            user=self,
            is_active=True
        ).filter(
            models.Q(end_date__isnull=True) | models.Q(end_date__gt=timezone.now())
        ).first()

        return active_ban

    def get_active_subscription(self):
        """
        Get the user's active subscription, if any.
        Uses caching to improve performance.
        """
        cache_key = f"user:{self.id}:active_subscription"
        cached_subscription = cache.get(cache_key)

        if cached_subscription is not None:
            if cached_subscription == "NONE":
                return None
            try:
                return Subscription.objects.get(id=cached_subscription)
            except Subscription.DoesNotExist:
                cache.delete(cache_key)

        try:
            subscription = Subscription.objects.filter(
                user=self,
                status='active'
            ).select_related('plan').latest('created_at')
            cache.set(cache_key, subscription.id, timeout=3600)  # Cache for 1 hour
            return subscription
        except Subscription.DoesNotExist:
            cache.set(cache_key, "NONE", timeout=3600)  # Cache for 1 hour
            return None

    def has_active_subscription(self):
        return self.get_active_subscription() is not None

    def get_subscription_plan(self):
        subscription = self.get_active_subscription()
        if subscription:
            return subscription.plan
        try:
            return Plan.objects.get(slug='free')
        except Plan.DoesNotExist:
            return None

    def has_reached_chat_limit(self):
        subscription = self.get_active_subscription()
        if subscription:
            return subscription.has_reached_chat_limit()
        free_limit = 5  # Default free daily limit of 5 chats/day for Starter plan
        if hasattr(settings, 'SUBSCRIPTION_PLANS') and 'free' in settings.SUBSCRIPTION_PLANS:
            free_limit = settings.SUBSCRIPTION_PLANS['free'].get('chat_messages_limit', 5)
        today = timezone.now().date()
        if not self.last_chat_date or self.last_chat_date != today:
            return False
        return self.daily_chat_messages_used >= free_limit

    def increment_chat_usage(self):
        today = timezone.now().date()
        if not self.last_chat_date or self.last_chat_date != today:
            self.daily_chat_messages_used = 0
        self.daily_chat_messages_used += 1
        self.chat_messages_used += 1
        self.last_chat_date = today
        self.save(update_fields=['chat_messages_used', 'daily_chat_messages_used', 'last_chat_date'])

    def is_password_expired(self):
        if not self.password_changed_at:
            return True
        expiry_date = self.password_changed_at + timedelta(days=self.password_expiry_days)
        return timezone.now() > expiry_date

    def password_days_remaining(self):
        if not self.password_changed_at:
            return 0
        expiry_date = self.password_changed_at + timedelta(days=self.password_expiry_days)
        remaining = (expiry_date - timezone.now()).days
        return max(0, remaining)

    def is_password_in_history(self, password):
        if not self.password_history:
            return False
        return password in self.password_history


@receiver(post_save, sender=User)
def update_user_groups(sender, instance, created, **kwargs):
    visitor_group, _ = Group.objects.get_or_create(name='Visitor')
    student_group, _ = Group.objects.get_or_create(name='Student')
    admin_group, _ = Group.objects.get_or_create(name='Admin')

    instance.groups.remove(visitor_group, student_group, admin_group)

    if instance.role == User.VISITOR:
        instance.groups.add(visitor_group)
    elif instance.role == User.STUDENT:
        instance.groups.add(student_group)
    elif instance.role == User.ADMIN:
        instance.groups.add(admin_group)
        if not instance.is_staff:
            instance.is_staff = True
            instance.save(update_fields=['is_staff'])

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='userprofile')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    nickname = models.CharField(max_length=50, unique=True, null=True, blank=True)
    is_moderator = models.BooleanField(default=False)

    def __str__(self):
        return self.nickname or self.user.username