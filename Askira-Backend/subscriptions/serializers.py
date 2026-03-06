"""
Serializers for the subscriptions app.
"""

from rest_framework import serializers
from .models import Plan, Subscription, Coupon, Payment, SubscriptionFeature, PaymentMethod

class PlanSerializer(serializers.ModelSerializer):
    """
    Serializer for the Plan model.
    """
    class Meta:
        model = Plan
        fields = [
            'id', 'name', 'slug', 'price', 'billing_cycle', 'description',
            'features', 'is_active', 'is_best_value', 'chat_messages_limit'
        ]
        read_only_fields = ['id', 'slug']

    def validate_price(self, value):
        """
        Validate that the price is positive.
        """
        if value < 0:
            raise serializers.ValidationError("Price must not be negative.")
        return value

class CouponSerializer(serializers.ModelSerializer):
    """
    Serializer for the Coupon model.
    """
    class Meta:
        model = Coupon
        fields = [
            'id', 'code', 'discount_type', 'discount_value',
            'valid_from', 'valid_until', 'is_active'
        ]
        read_only_fields = ['id']

class SubscriptionSerializer(serializers.ModelSerializer):
    """
    Serializer for the Subscription model.
    """
    plan = PlanSerializer(read_only=True)
    plan_id = serializers.PrimaryKeyRelatedField(
        queryset=Plan.objects.filter(is_active=True),
        write_only=True,
        source='plan',
        required=True
    )
    coupon_code = serializers.CharField(write_only=True, required=False, allow_blank=True)
    remaining_chats = serializers.SerializerMethodField()

    class Meta:
        model = Subscription
        fields = [
            'id', 'user', 'plan', 'plan_id', 'status', 'start_date', 'end_date',
            'trial_end', 'cancel_at_period_end', 'canceled_at',
            'current_period_start', 'current_period_end', 'chat_messages_used',
            'custom_amount', 'coupon', 'coupon_code', 'created_at', 'updated_at',
            'remaining_chats'
        ]
        read_only_fields = [
            'id', 'user', 'status', 'start_date', 'end_date', 'trial_end',
            'canceled_at', 'current_period_start', 'current_period_end',
            'chat_messages_used', 'coupon', 'created_at', 'updated_at',
            'remaining_chats'
        ]

    def validate(self, data):
        """
        Validate that the user is eligible for the selected plan.
        """
        plan = data.get('plan')
        user = self.context['request'].user

        if plan and not plan.is_eligible_for_user(user):
            if plan.user_type == 'student':
                raise serializers.ValidationError({
                    "plan_id": "This plan is only available for students. Please update your profile to student status or select a different plan."
                })
            else:
                raise serializers.ValidationError({
                    "plan_id": "You are not eligible for this plan."
                })

        return data

    def validate_custom_amount(self, value):
        """
        Validate that the custom amount is positive if provided.
        """
        if value is not None and value <= 0:
            raise serializers.ValidationError("Custom amount must be greater than zero.")
        return value

    def validate_coupon_code(self, value):
        """
        Validate the coupon code.
        """
        if not value:
            return None

        try:
            coupon = Coupon.objects.get(code=value, is_active=True)
            if not coupon.is_valid():
                raise serializers.ValidationError("This coupon is no longer valid.")
            return coupon
        except Coupon.DoesNotExist:
            raise serializers.ValidationError("Invalid coupon code.")

    def get_remaining_chats(self, obj):
        """
        Calculate the remaining chat messages for the subscription.
        """
        # First check if unused chats have expired and reset if needed
        obj.check_and_reset_expired_chats()

        # Defensive: If plan is missing, return 0
        if not obj.plan:
            return 0

        # Get the chat limit from the plan
        chat_limit = obj.plan.chat_messages_limit

        # Calculate remaining chats based on the limit type
        if obj.plan.chat_limit_type == 'daily':
            # For daily limits, check the subscription's daily usage
            from django.utils import timezone
            today = timezone.now().date()

            if not obj.last_chat_reset or obj.last_chat_reset != today:
                return chat_limit

            daily_used = obj.daily_chat_count
            return max(0, chat_limit - daily_used)
        else:
            # For total limits, calculate based on the subscription's total usage
            return max(0, chat_limit - obj.chat_messages_used)

    def create(self, validated_data):
        """
        Create a new subscription.
        """
        coupon = validated_data.pop('coupon_code', None)
        user = self.context['request'].user

        # Create the subscription
        subscription = Subscription.objects.create(
            user=user,
            coupon=coupon,
            **validated_data
        )

        return subscription

class PaymentSerializer(serializers.ModelSerializer):
    """
    Serializer for the Payment model.
    """
    class Meta:
        model = Payment
        fields = [
            'id', 'user', 'subscription', 'amount', 'currency',
            'status', 'payment_method', 'receipt_url', 'created_at'
        ]
        read_only_fields = ['id', 'user', 'created_at']

class CheckoutSessionSerializer(serializers.Serializer):
    """
    Serializer for creating a checkout session.
    """
    plan_id = serializers.PrimaryKeyRelatedField(
        queryset=Plan.objects.filter(is_active=True)
    )
    coupon_code = serializers.CharField(required=False, allow_blank=True)
    success_url = serializers.URLField(required=False)
    cancel_url = serializers.URLField(required=False)

    def validate_coupon_code(self, value):
        """
        Validate the coupon code.
        """
        if not value:
            return None

        try:
            coupon = Coupon.objects.get(code=value, is_active=True)
            if not coupon.is_valid():
                raise serializers.ValidationError("This coupon is no longer valid.")
            return coupon
        except Coupon.DoesNotExist:
            raise serializers.ValidationError("Invalid coupon code.")

class SubscriptionFeatureSerializer(serializers.ModelSerializer):
    """
    Serializer for the SubscriptionFeature model.
    """
    plans = serializers.PrimaryKeyRelatedField(
        queryset=Plan.objects.filter(is_active=True),
        many=True,
        required=False
    )

    class Meta:
        model = SubscriptionFeature
        fields = [
            'id', 'name', 'description', 'feature_type', 'price',
            'is_recurring', 'billing_cycle', 'is_active',
            'stripe_price_id', 'plans', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate_price(self, value):
        """
        Validate that the price is positive.
        """
        if value < 0:
            raise serializers.ValidationError("Price must not be negative.")
        return value

class PaymentMethodSerializer(serializers.ModelSerializer):
    """
    Serializer for the PaymentMethod model.
    """
    # Fields for creating a new payment method
    # card_number = serializers.CharField(write_only=True, required=False)
    # expiry_month = serializers.CharField(write_only=True, required=False)
    # expiry_year = serializers.CharField(write_only=True, required=False)
    # cvc = serializers.CharField(write_only=True, required=False)
    name_on_card = serializers.CharField(write_only=True, required=False)
    billing_address = serializers.JSONField(write_only=True, required=False)
    payment_method_id = serializers.CharField()

    class Meta:
        model = PaymentMethod
        fields = [
            'id', 'user', 'stripe_payment_method_id', 'brand', 'last4',
            'exp_month', 'exp_year', 'is_default', 'billing_details',
            'created_at', 'updated_at', 'card_number', 'expiry_month',
            'expiry_year', 'cvc', 'name_on_card', 'billing_address',
            'payment_method_id'
        ]
        read_only_fields = [
            'id', 'user', 'stripe_payment_method_id', 'brand', 'last4',
            'exp_month', 'exp_year', 'is_default', 'billing_details',
            'created_at', 'updated_at'
        ]

    def create(self, validated_data):
        """
        Create a new payment method using Stripe.
        """
        from .services import StripeService
        import stripe

        # Extract card details
        card_number = validated_data.pop('card_number', None)
        expiry_month = validated_data.pop('expiry_month', None)
        expiry_year = validated_data.pop('expiry_year', None)
        cvc = validated_data.pop('cvc', None)
        name_on_card = validated_data.pop('name_on_card', None)
        billing_address = validated_data.pop('billing_address', None)

        if not all([card_number, expiry_month, expiry_year, cvc]):
            raise serializers.ValidationError("Card details are required.")

        user = self.context['request'].user

        try:
            # Create a payment method in Stripe
            payment_method = stripe.PaymentMethod.create(
                type='card',
                card={
                    'number': card_number,
                    'exp_month': int(expiry_month),
                    'exp_year': int(expiry_year),
                    'cvc': cvc,
                },
                billing_details={
                    'name': name_on_card,
                    'address': billing_address
                } if name_on_card and billing_address else None
            )

            # Attach the payment method to the customer
            try:
                customer_id = None
                if user.stripe_customer_id:
                    try:
                        customer = stripe.Customer.retrieve(user.stripe_customer_id)
                        customer_id = customer.id
                    except stripe.error.StripeError:
                        user.stripe_customer_id = None
                        user.save(update_fields=['stripe_customer_id'])

                if not user.stripe_customer_id:
                    customers = stripe.Customer.list(email=user.email, limit=1)
                    if customers and customers.data:
                        customer_id = customers.data[0].id
                        user.stripe_customer_id = customer_id
                        user.save(update_fields=['stripe_customer_id'])
                    else:
                        customer = StripeService.create_customer(user)
                        customer_id = customer.id
                        user.stripe_customer_id = customer_id
                        user.save(update_fields=['stripe_customer_id'])
            except Exception as e:
                raise serializers.ValidationError(f"Error finding or creating customer: {str(e)}")

            stripe.PaymentMethod.attach(
                payment_method.id,
                customer=customer_id
            )

            # Check if this is the first payment method for the user
            is_default = not PaymentMethod.objects.filter(user=user).exists()

            if is_default:
                stripe.Customer.modify(
                    customer_id,
                    invoice_settings={
                        'default_payment_method': payment_method.id
                    }
                )

            payment_method_obj = PaymentMethod.objects.create(
                user=user,
                stripe_payment_method_id=payment_method.id,
                brand=payment_method.card.brand,
                last4=payment_method.card.last4,
                exp_month=payment_method.card.exp_month,
                exp_year=payment_method.card.exp_year,
                is_default=is_default,
                billing_details=payment_method.billing_details.to_dict() if hasattr(payment_method.billing_details, 'to_dict') else {}
            )

            return payment_method_obj

        except stripe.error.CardError as e:
            raise serializers.ValidationError(f"Card error: {e.error.message}")
        except stripe.error.StripeError as e:
            raise serializers.ValidationError(f"Payment processing error: {str(e)}")
        except Exception as e:
            raise serializers.ValidationError(f"An error occurred: {str(e)}")