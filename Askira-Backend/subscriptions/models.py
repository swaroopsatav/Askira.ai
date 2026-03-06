from django.db import models
from django.conf import settings
from django.utils import timezone
import uuid
from core.utils.encryption_service import encryption_service


class Plan(models.Model):
    """
    Represents a subscription plan with pricing and features.
    """
    BILLING_CYCLE_CHOICES = [
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]

    USER_TYPE_CHOICES = [
        ('all', 'All Users'),
        ('student', 'Students Only'),
    ]

    LIMIT_TYPE_CHOICES = [
        ('total', 'Total Limit'),
        ('daily', 'Daily Limit'),
    ]

    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    stripe_price_id = models.CharField(max_length=100, blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    billing_cycle = models.CharField(max_length=20, choices=BILLING_CYCLE_CHOICES, default='monthly')
    description = models.TextField(blank=True)
    features = models.JSONField(default=dict)
    is_active = models.BooleanField(default=True)
    is_best_value = models.BooleanField(default=False)
    chat_messages_limit = models.IntegerField(default=100)
    chat_limit_type = models.CharField(max_length=10, choices=LIMIT_TYPE_CHOICES, default='total',
                                       help_text="Whether the chat limit is a total limit or a daily limit")
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES, default='all',
                                 help_text="Specifies which user types this plan is available for")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.get_billing_cycle_display()})"

    def is_eligible_for_user(self, user):
        """
        Check if a user is eligible for this plan based on their role.

        Args:
            user: The user to check eligibility for

        Returns:
            bool: True if the user is eligible, False otherwise
        """
        # All users can access 'all' plans
        if self.user_type == 'all':
            return True

        # Only students can access 'student' plans
        if self.user_type == 'student':
            return user.is_student()

        # Default to False for any other user_type
        return False


class Coupon(models.Model):
    """
    Represents a discount coupon that can be applied to subscriptions.
    """
    DISCOUNT_TYPE_CHOICES = [
        ('percentage', 'Percentage'),
        ('fixed', 'Fixed Amount'),
    ]

    code = models.CharField(max_length=50, unique=True)
    stripe_coupon_id = models.CharField(max_length=100, blank=True, null=True)
    discount_type = models.CharField(max_length=20, choices=DISCOUNT_TYPE_CHOICES)
    discount_value = models.DecimalField(max_digits=10, decimal_places=2)
    valid_from = models.DateTimeField(default=timezone.now)
    valid_until = models.DateTimeField(blank=True, null=True)
    max_uses = models.IntegerField(default=0)  # 0 means unlimited
    times_used = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.code

    def is_valid(self):
        now = timezone.now()
        if not self.is_active:
            return False
        if self.valid_until and now > self.valid_until:
            return False
        if now < self.valid_from:
            return False
        if self.max_uses > 0 and self.times_used >= self.max_uses:
            return False
        return True


class Subscription(models.Model):
    """
    Represents a user's subscription to a plan.
    """
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('past_due', 'Past Due'),
        ('canceled', 'Canceled'),
        ('trialing', 'Trialing'),
        ('incomplete', 'Incomplete'),
        ('incomplete_expired', 'Incomplete Expired'),
        ('unpaid', 'Unpaid'),
        ('paused', 'Paused'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='subscriptions',
                             db_index=True)
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, db_index=True)
    stripe_subscription_id = models.CharField(max_length=100, blank=True, null=True, db_index=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='incomplete', db_index=True)
    start_date = models.DateTimeField(default=timezone.now, db_index=True)
    end_date = models.DateTimeField(blank=True, null=True, db_index=True)
    trial_end = models.DateTimeField(blank=True, null=True)
    cancel_at_period_end = models.BooleanField(default=False)
    canceled_at = models.DateTimeField(blank=True, null=True)
    current_period_start = models.DateTimeField(blank=True, null=True)
    current_period_end = models.DateTimeField(blank=True, null=True, db_index=True)
    chat_messages_used = models.IntegerField(default=0)
    daily_chat_count = models.IntegerField(default=0)
    last_chat_reset = models.DateField(null=True, blank=True)
    custom_amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True,
                                        help_text="Custom subscription amount that overrides the plan price")
    coupon = models.ForeignKey(Coupon, on_delete=models.SET_NULL, blank=True, null=True)

    # Fields for scheduled plan changes
    scheduled_plan_id = models.IntegerField(blank=True, null=True,
                                            help_text="ID of the plan scheduled to replace the current plan")
    scheduled_change_date = models.DateTimeField(blank=True, null=True,
                                                 help_text="Date when the scheduled plan change will take effect")

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['status', 'end_date']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.plan.name}"

    @property
    def is_active(self):
        return self.status == 'active' and (self.end_date is None or self.end_date > timezone.now())

    def check_and_reset_expired_chats(self):
        """
        Check if unused chats have expired and reset the counter if needed.
        Chats expire after 30 days of inactivity.
        """
        now = timezone.now()
        # If it's been more than 30 days since the last reset, reset the counter
        if self.last_chat_reset and (now.date() - self.last_chat_reset).days >= 30:
            self.chat_messages_used = 0
            self.last_chat_reset = now.date()
            self.save(update_fields=['chat_messages_used', 'last_chat_reset'])
            return True
        return False

    def has_reached_chat_limit(self):
        # First check if unused chats have expired and reset if needed
        self.check_and_reset_expired_chats()

        # Check if the plan has a daily limit or a total limit
        if self.plan.chat_limit_type == 'daily':
            # For daily limits, we need to check the user's daily usage
            today = timezone.now().date()

            # If the user hasn't chatted today, they haven't reached the limit
            if not self.last_chat_reset or self.last_chat_reset != today:
                return False

            # Check if the user has reached their daily limit
            return self.daily_chat_count >= self.plan.chat_messages_limit
        else:
            # For total limits, check against the subscription's total usage
            return self.chat_messages_used >= self.plan.chat_messages_limit

    def increment_chat_usage(self):
        today = timezone.now().date()
        if self.last_chat_reset != today:
            self.daily_chat_count = 0
            self.last_chat_reset = today
        self.daily_chat_count += 1
        self.save(update_fields=['daily_chat_count', 'last_chat_reset'])


class Payment(models.Model):
    """
    Represents a payment for a subscription.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('succeeded', 'Succeeded'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payments', db_index=True)
    subscription = models.ForeignKey(Subscription, on_delete=models.SET_NULL, blank=True, null=True,
                                     related_name='payments', db_index=True)
    stripe_payment_intent_id = models.CharField(max_length=100, blank=True, null=True, db_index=True)
    stripe_charge_id = models.CharField(max_length=100, blank=True, null=True, db_index=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', db_index=True)
    payment_method = models.CharField(max_length=50, blank=True, null=True)
    receipt_url = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['subscription', 'status']),
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.amount} {self.currency} - {self.get_status_display()}"


class SubscriptionFeature(models.Model):
    """
    Represents a feature that can be added to a subscription plan.
    This allows for more flexible subscription offerings by enabling
    add-on features that can be purchased separately.
    """
    FEATURE_TYPE_CHOICES = [
        ('addon', 'Add-on'),
        ('upgrade', 'Upgrade'),
        ('service', 'Service'),
    ]

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    feature_type = models.CharField(max_length=20, choices=FEATURE_TYPE_CHOICES, default='addon')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    is_recurring = models.BooleanField(default=True, help_text="Whether this feature is billed recurringly or one-time")
    billing_cycle = models.CharField(max_length=20, choices=Plan.BILLING_CYCLE_CHOICES, default='monthly')
    is_active = models.BooleanField(default=True)
    stripe_price_id = models.CharField(max_length=100, blank=True, null=True)
    plans = models.ManyToManyField(Plan, related_name='available_features', blank=True,
                                   help_text="Plans this feature is available for")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.get_feature_type_display()})"


class PaymentMethod(models.Model):
    """
    Represents a payment method associated with a user.
    """
    BRAND_CHOICES = [
        ('visa', 'Visa'),
        ('mastercard', 'Mastercard'),
        ('amex', 'American Express'),
        ('discover', 'Discover'),
        ('jcb', 'JCB'),
        ('diners', 'Diners Club'),
        ('unionpay', 'UnionPay'),
        ('unknown', 'Unknown'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payment_methods',
                             db_index=True)
    stripe_payment_method_id = models.CharField(max_length=100, unique=True, db_index=True)
    brand = models.CharField(max_length=20, choices=BRAND_CHOICES, default='unknown')
    last4_encrypted = models.TextField(blank=True, null=True)
    exp_month = models.IntegerField()
    exp_year = models.IntegerField()
    is_default = models.BooleanField(default=False)
    billing_details_encrypted = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['user', 'is_default']),
        ]

    @property
    def last4(self):
        """Get the decrypted last4 digits."""
        return encryption_service.decrypt(self.last4_encrypted) if self.last4_encrypted else ""

    @last4.setter
    def last4(self, value):
        """Encrypt the last4 digits before saving."""
        if value:
            self.last4_encrypted = encryption_service.encrypt(value)
        else:
            self.last4_encrypted = None

    @property
    def billing_details(self):
        """Get the decrypted billing details."""
        if not self.billing_details_encrypted:
            return {}
        import json
        decrypted = encryption_service.decrypt(self.billing_details_encrypted)
        return json.loads(decrypted) if decrypted else {}

    @billing_details.setter
    def billing_details(self, value):
        """Encrypt the billing details before saving."""
        if value:
            import json
            json_str = json.dumps(value)
            self.billing_details_encrypted = encryption_service.encrypt(json_str)
        else:
            self.billing_details_encrypted = None

    def __str__(self):
        return f"{self.user.username} - {self.brand} •••• {self.last4}"