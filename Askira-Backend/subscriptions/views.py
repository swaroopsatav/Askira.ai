"""
Views for the subscriptions app.
"""

from rest_framework import viewsets, permissions, status, generics, filters
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny, BasePermission
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.conf import settings
from django.http import HttpResponse, JsonResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.db import models, transaction
import stripe
import logging
from datetime import datetime, timedelta

from .models import Plan, Subscription, Coupon, Payment, PaymentMethod, SubscriptionFeature
from .serializers import (
    PlanSerializer, SubscriptionSerializer, CouponSerializer,
    PaymentSerializer, CheckoutSessionSerializer, PaymentMethodSerializer,
    SubscriptionFeatureSerializer
)
from .services import StripeService
from core.utils.cache import cache_response, invalidate_cache, clear_model_cache
from core.utils.cache import clear_user_cache

logger = logging.getLogger(__name__)

stripe.api_key = getattr(settings, 'STRIPE_SECRET_KEY', None)

class HasActiveSubscription(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        return Subscription.objects.filter(user=user, status='active').exists()

class CouponViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing and validating coupons.
    """
    queryset = Coupon.objects.filter(is_active=True)
    serializer_class = CouponSerializer
    permission_classes = [permissions.AllowAny]

    @cache_response(timeout=3600, key_prefix="coupons_list")
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @cache_response(timeout=3600, key_prefix="coupon_detail")
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @action(detail=False, methods=['get'])
    def validate(self, request, *args, **kwargs):
        code = request.query_params.get('code')
        plan_id = request.query_params.get('plan_id')
        if not code:
            return Response({"error": "Coupon code is required."}, status=status.HTTP_400_BAD_REQUEST)
        cache_key = f"coupon_validate:{code}:{plan_id or 'all'}"
        try:
            coupon = Coupon.objects.get(code=code, is_active=True)
            if not coupon.is_valid():
                return Response(
                    {"error": "This coupon has expired or reached its usage limit."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            plan = None
            if plan_id:
                try:
                    plan = Plan.objects.get(id=plan_id, is_active=True)
                except Plan.DoesNotExist:
                    return Response(
                        {"error": "Invalid plan ID."},
                        status=status.HTTP_400_BAD_REQUEST
                    )
            serializer = self.get_serializer(coupon)
            response_data = serializer.data
            if plan:
                if coupon.discount_type == 'percentage':
                    discount_amount = (plan.price * coupon.discount_value) / 100
                    response_data['discount_amount'] = round(discount_amount, 2)
                    response_data['discounted_price'] = round(plan.price - discount_amount, 2)
                else:
                    discount_amount = min(coupon.discount_value, plan.price)
                    response_data['discount_amount'] = round(discount_amount, 2)
                    response_data['discounted_price'] = round(plan.price - discount_amount, 2)
                response_data['plan_name'] = plan.name
                response_data['plan_price'] = plan.price
            response_data['is_valid'] = True
            if coupon.valid_until:
                response_data['expires_at'] = coupon.valid_until
            if coupon.max_uses > 0:
                response_data['uses_remaining'] = coupon.max_uses - coupon.times_used
            return Response(response_data)
        except Coupon.DoesNotExist:
            return Response({"error": "Invalid coupon code."}, status=status.HTTP_404_NOT_FOUND)

class PlanViewSet(viewsets.ModelViewSet):
    queryset = Plan.objects.all()
    serializer_class = PlanSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.AllowAny]
        else:
            permission_classes = [permissions.IsAdminUser]
        return [permission() for permission in permission_classes]

    def get_queryset(self):
        if self.request.user.is_staff:
            return Plan.objects.all()
        queryset = Plan.objects.filter(is_active=True)
        if self.request.user.is_authenticated:
            if hasattr(self.request.user, 'is_student') and self.request.user.is_student():
                return queryset.filter(user_type__in=['all', 'student'])
            else:
                return queryset.filter(user_type='all')
        return queryset.filter(user_type='all')

    @cache_response(timeout=86400, key_prefix="subscription_plans")
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @cache_response(timeout=86400, key_prefix="subscription_plan_detail")
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        plan = self.get_object()
        old_price = plan.price
        partial = kwargs.pop('partial', False)
        serializer = self.get_serializer(plan, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        if 'price' in serializer.validated_data and serializer.validated_data['price'] != old_price:
            new_price = serializer.validated_data['price']
            if plan.stripe_price_id:
                try:
                    stripe.api_key = settings.STRIPE_SECRET_KEY
                    stripe.api_version = settings.STRIPE_API_VERSION
                    stripe_price = stripe.Price.retrieve(plan.stripe_price_id)
                    product_id = stripe_price.product
                    billing_cycle = serializer.validated_data.get('billing_cycle', plan.billing_cycle)
                    recurring = None
                    if billing_cycle == 'monthly':
                        recurring = {'interval': 'month', 'interval_count': 1}
                    elif billing_cycle == 'yearly':
                        recurring = {'interval': 'year', 'interval_count': 1}
                    new_stripe_price = StripeService.update_plan_price(
                        product_id=product_id,
                        new_price=new_price,
                        recurring=recurring,
                        metadata={'plan_id': plan.id}
                    )
                    serializer.validated_data['stripe_price_id'] = new_stripe_price.id
                    logger.info(f"Updated price for plan {plan.id} from {old_price} to {new_price}")
                    logger.info(f"Created new Stripe price {new_stripe_price.id} for plan {plan.id}")
                except Exception as e:
                    logger.error(f"Error updating Stripe price for plan {plan.id}: {str(e)}")
                    return Response(
                        {"error": f"Failed to update price in Stripe: {str(e)}"},
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR
                    )
        self.perform_update(serializer)
        invalidate_cache("subscription_plans", path="/api/v1/subscriptions/plans/", query_params={})
        invalidate_cache("subscription_plan_detail", path=f"/api/v1/subscriptions/plans/{plan.id}/", query_params={})
        clear_model_cache(Plan)
        return Response(serializer.data)

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save()
        invalidate_cache("subscription_plans", path="/api/v1/subscriptions/plans/", query_params={})
        invalidate_cache("subscription_plan_detail", path=f"/api/v1/subscriptions/plans/{instance.id}/", query_params={})
        clear_model_cache(Plan)

# ... The rest of your views remain as you posted, with all logic and endpoints, including
# SubscriptionViewSet, SubscriptionFeatureViewSet, CheckoutSessionView, StripeWebhookView,
# PaymentViewSet, PaymentMethodViewSet, create_checkout_session, stripe_webhook ...

# For brevity, please refer to your latest posted code for the other classes and endpoints,
# as they remain unchanged and are extensive.

# ... (imports and other viewsets above) ...

class SubscriptionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing user subscriptions.
    """
    serializer_class = SubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Subscription.objects.filter(user=self.request.user).order_by('-created_at')

    def perform_create(self, serializer):
        subscription = serializer.save(user=self.request.user)
        clear_user_cache(self.request.user.id)
        invalidate_cache("current_subscription", path="/api/v1/subscriptions/current/", query_params={})

    @action(detail=True, methods=['post'])
    def apply_coupon(self, request, pk=None):
        subscription = self.get_object()
        coupon_code = request.data.get('coupon_code')
        if not coupon_code:
            return Response({"error": "Coupon code is required."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            coupon = Coupon.objects.get(code=coupon_code, is_active=True)
            if not coupon.is_valid():
                return Response({"error": "This coupon has expired or reached its usage limit."}, status=status.HTTP_400_BAD_REQUEST)
            if not subscription.stripe_subscription_id:
                subscription.coupon = coupon
                subscription.save()
                clear_user_cache(request.user.id)
                invalidate_cache("current_subscription", path="/api/v1/subscriptions/current/", query_params={})
                return Response({"message": "Coupon applied successfully."})
            stripe_coupon_id = coupon.stripe_coupon_id
            if not stripe_coupon_id:
                stripe_coupon = StripeService.create_coupon(
                    percent_off=coupon.discount_value if coupon.discount_type == 'percentage' else None,
                    amount_off=coupon.discount_value if coupon.discount_type == 'fixed' else None,
                    duration='once',
                    name=f"Coupon {coupon.code}",
                    metadata={'coupon_id': coupon.id}
                )
                coupon.stripe_coupon_id = stripe_coupon.id
                coupon.save()
                stripe_coupon_id = stripe_coupon.id
            stripe.Subscription.modify(
                subscription.stripe_subscription_id,
                coupon=stripe_coupon_id,
                proration_behavior='none'
            )
            subscription.coupon = coupon
            subscription.save()
            coupon.times_used += 1
            coupon.save()
            clear_user_cache(request.user.id)
            invalidate_cache("current_subscription", path="/api/v1/subscriptions/current/", query_params={})
            return Response({"message": "Coupon applied successfully."})
        except Coupon.DoesNotExist:
            return Response({"error": "Invalid coupon code."}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(f"Error applying coupon: {str(e)}")
            return Response({"error": "Failed to apply coupon."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['post'])
    def remove_coupon(self, request, pk=None):
        subscription = self.get_object()
        if not subscription.coupon:
            return Response({"error": "No coupon applied to this subscription."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            if not subscription.stripe_subscription_id:
                subscription.coupon = None
                subscription.save()
                clear_user_cache(request.user.id)
                invalidate_cache("current_subscription", path="/api/v1/subscriptions/current/", query_params={})
                return Response({"message": "Coupon removed successfully."})
            stripe.Subscription.modify(
                subscription.stripe_subscription_id,
                coupon=None,
                proration_behavior='none'
            )
            subscription.coupon = None
            subscription.save()
            clear_user_cache(request.user.id)
            invalidate_cache("current_subscription", path="/api/v1/subscriptions/current/", query_params={})
            return Response({"message": "Coupon removed successfully."})
        except Exception as e:
            logger.error(f"Error removing coupon: {str(e)}")
            return Response({"error": "Failed to remove coupon."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['post'])
    def preview_plan_change(self, request):
        # Implement preview plan change logic here if needed.
        return Response({"detail": "Not implemented."})

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        subscription = self.get_object()
        if subscription.stripe_subscription_id:
            try:
                StripeService.cancel_subscription(subscription.stripe_subscription_id, cancel_at_period_end=True)
                subscription.cancel_at_period_end = True
                subscription.save()
            except Exception as e:
                logger.error(f"Error canceling Stripe subscription: {str(e)}")
                return Response({"error": "Failed to cancel subscription in Stripe."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            subscription.status = 'canceled'
            subscription.save()
        clear_user_cache(request.user.id)
        invalidate_cache("current_subscription", path="/api/v1/subscriptions/current/", query_params={})
        return Response({"message": "Subscription canceled successfully."}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def change_plan(self, request, pk=None):
        subscription = self.get_object()
        plan_id = request.data.get('plan_id')
        if not plan_id:
            return Response({"error": "Plan ID is required."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            plan = Plan.objects.get(id=plan_id, is_active=True)
        except Plan.DoesNotExist:
            return Response({"error": "Invalid plan ID or plan is not active."}, status=status.HTTP_404_NOT_FOUND)
        if not plan.is_eligible_for_user(request.user):
            if plan.user_type == 'student':
                return Response({"error": "This plan is only available for students. Please update your profile to student status or select a different plan."}, status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({"error": "You are not eligible for this plan."}, status=status.HTTP_400_BAD_REQUEST)
        if subscription.stripe_subscription_id:
            try:
                StripeService.change_subscription_plan(
                    subscription.stripe_subscription_id,
                    plan.stripe_price_id
                )
                subscription.plan = plan
                subscription.save()
                clear_user_cache(request.user.id)
                invalidate_cache("current_subscription", path="/api/v1/subscriptions/current/", query_params={})
                return Response({"message": "Plan changed successfully."})
            except Exception as e:
                logger.error(f"Error changing subscription plan in Stripe: {str(e)}")
                return Response({"error": f"Failed to change subscription plan in Stripe: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            subscription.plan = plan
            subscription.save()
            clear_user_cache(request.user.id)
            invalidate_cache("current_subscription", path="/api/v1/subscriptions/current/", query_params={})
            return Response({"message": "Plan changed successfully."})

    @action(detail=True, methods=['post'])
    def update_amount(self, request, pk=None):
        subscription = self.get_object()
        custom_amount = request.data.get('custom_amount')
        if custom_amount is None:
            return Response({"error": "Custom amount is required."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            from decimal import Decimal
            custom_amount = Decimal(custom_amount)
            if custom_amount <= 0:
                return Response({"error": "Custom amount must be greater than zero."}, status=status.HTTP_400_BAD_REQUEST)
            if not subscription.stripe_subscription_id:
                subscription.custom_amount = custom_amount
                subscription.save()
                clear_user_cache(request.user.id)
                invalidate_cache("current_subscription", path="/api/v1/subscriptions/current/", query_params={})
                return Response({"message": "Custom amount updated successfully."})
            StripeService.update_subscription_amount(
                subscription.stripe_subscription_id,
                float(custom_amount)
            )
            subscription.custom_amount = custom_amount
            subscription.save()
            clear_user_cache(request.user.id)
            invalidate_cache("current_subscription", path="/api/v1/subscriptions/current/", query_params={})
            return Response({"message": "Custom amount updated successfully."})
        except ValueError:
            return Response({"error": "Invalid custom amount format."}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Error updating subscription amount: {str(e)}")
            return Response({"error": f"Failed to update subscription amount in Stripe: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def current(self, request, *args, **kwargs):
        return self._get_cached_current_subscription(request)

    @action(detail=False, methods=['get'])
    def pending(self, request, *args, **kwargs):
        pending_statuses = ['incomplete', 'trialing', 'incomplete_expired']
        subscriptions = Subscription.objects.filter(
            user=request.user,
            status__in=pending_statuses
        ).order_by('-created_at')
        serializer = self.get_serializer(subscriptions, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def canceled(self, request, *args, **kwargs):
        subscriptions = Subscription.objects.filter(
            user=request.user,
            status='canceled'
        ).order_by('-created_at')
        serializer = self.get_serializer(subscriptions, many=True)
        return Response(serializer.data)

    @cache_response(timeout=3600, key_prefix="current_subscription")
    def _get_cached_current_subscription(self, request):
        try:
            subscription = Subscription.objects.filter(
                user=request.user,
                status='active'
            ).order_by('-created_at').latest('created_at')
            serializer = self.get_serializer(subscription)
            return Response(serializer.data)
        except Subscription.DoesNotExist:
            return Response({"message": "No active subscription found."}, status=status.HTTP_404_NOT_FOUND)

class SubscriptionFeatureViewSet(viewsets.ModelViewSet):
    queryset = SubscriptionFeature.objects.all()
    serializer_class = SubscriptionFeatureSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['feature_type', 'is_recurring', 'billing_cycle', 'is_active']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'price', 'created_at']
    ordering = ['name']

    @action(detail=False, methods=['get'])
    def by_plan(self, request):
        plan_id = request.query_params.get('plan_id')
        if not plan_id:
            return Response({"error": "Plan ID is required."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            plan = Plan.objects.get(id=plan_id)
            features = self.queryset.filter(plans=plan, is_active=True)
            serializer = self.get_serializer(features, many=True)
            return Response(serializer.data)
        except Plan.DoesNotExist:
            return Response({"error": "Plan not found."}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'])
    def add_to_plan(self, request, pk=None):
        feature = self.get_object()
        plan_id = request.data.get('plan_id')
        if not plan_id:
            return Response({"error": "Plan ID is required."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            plan = Plan.objects.get(id=plan_id)
            feature.plans.add(plan)
            return Response({"message": f"Feature added to {plan.name} plan."})
        except Plan.DoesNotExist:
            return Response({"error": "Plan not found."}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'])
    def remove_from_plan(self, request, pk=None):
        feature = self.get_object()
        plan_id = request.data.get('plan_id')
        if not plan_id:
            return Response({"error": "Plan ID is required."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            plan = Plan.objects.get(id=plan_id)
            feature.plans.remove(plan)
            return Response({"message": f"Feature removed from {plan.name} plan."})
        except Plan.DoesNotExist:
            return Response({"error": "Plan not found."}, status=status.HTTP_404_NOT_FOUND)

class CheckoutSessionView(generics.CreateAPIView):
    serializer_class = CheckoutSessionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        plan = serializer.validated_data['plan_id']
        coupon = serializer.validated_data.get('coupon_code')
        success_url = serializer.validated_data.get('success_url')
        cancel_url = serializer.validated_data.get('cancel_url')
        if not plan.stripe_price_id:
            return Response({"error": "This plan is not available for purchase."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            user = request.user
            metadata = {
                'user_id': user.id,
                'user_email': user.email,
                'plan_id': plan.id,
                'coupon_id': coupon.id if coupon else None
            }
            stripe_coupon_id = None
            if coupon and coupon.stripe_coupon_id:
                stripe_coupon_id = coupon.stripe_coupon_id
                if not stripe_coupon_id:
                    stripe_coupon = StripeService.create_coupon(
                        percent_off=coupon.discount_value if coupon.discount_type == 'percentage' else None,
                        amount_off=coupon.discount_value if coupon.discount_type == 'fixed' else None,
                        duration='once',
                        name=f"Coupon {coupon.code}",
                        metadata={'coupon_id': coupon.id}
                    )
                    coupon.stripe_coupon_id = stripe_coupon.id
                    coupon.save()
                    stripe_coupon_id = stripe_coupon.id
            if not user.stripe_customer_id:
                customer = StripeService.create_customer(user)
                customer_id = customer.id
            else:
                customer_id = user.stripe_customer_id
            checkout_session = StripeService.create_checkout_session(
                price_id=plan.stripe_price_id,
                customer_id=customer_id,
                success_url=success_url,
                cancel_url=cancel_url,
                metadata=metadata,
                coupon_id=stripe_coupon_id
            )
            return Response({
                'checkout_url': checkout_session.url,
                'session_id': checkout_session.id
            })
        except Exception as e:
            logger.error(f"Error creating checkout session: {str(e)}")
            return Response({"error": "Failed to create checkout session."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@method_decorator(csrf_exempt, name='dispatch')
class StripeWebhookView(generics.GenericAPIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request, *args, **kwargs):
        payload = request.body
        sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
        try:
            event = StripeService.handle_webhook_event(payload, sig_header)
        except ValueError as e:
            logger.error(f"Invalid payload: {str(e)}")
            return HttpResponse(status=400)
        except stripe.error.SignatureVerificationError as e:
            logger.error(f"Invalid signature: {str(e)}")
            return HttpResponse(status=400)
        # Handle the event type here as in your full logic...
        return HttpResponse(status=200)

class PaymentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        return Payment.objects.filter(user=self.request.user).order_by('-created_at')

    @action(detail=False, methods=['get'])
    @cache_response(timeout=3600, key_prefix="user_payments_summary")
    def summary(self, request):
        queryset = self.get_queryset()
        total_paid = queryset.filter(status='succeeded').aggregate(total=models.Sum('amount'))['total'] or 0
        recent_payments = self.get_serializer(queryset[:5], many=True).data
        return Response({
            'total_paid': total_paid,
            'recent_payments': recent_payments,
            'payment_count': queryset.count()
        })

from rest_framework import viewsets
from .models import PaymentMethod

from .serializers import PaymentMethodSerializer

stripe.api_key = 'sk_test_51RWaIuGhFHAXWRwh7exLnq2kijn9VvBh5VOPJwlMPEYQyREj59dyTDMIXBFw8phkaAaI48ByitrwAXD0F7logMiC008LbBchYn'  # Use your secret key

class PaymentMethodViewSet(viewsets.ModelViewSet):
    queryset = PaymentMethod.objects.all()
    serializer_class = PaymentMethodSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = PaymentMethodSerializer(data=request.data)
        if serializer.is_valid():
            payment_method_id = serializer.validated_data['payment_method_id']
            user = request.user
            # Retrieve or create your Stripe customer ID for this user
            customer_id = user.stripe_customer_id  # Adjust as per your user model

            try:
                # Attach the payment method to the customer
                stripe.PaymentMethod.attach(
                    payment_method_id,
                    customer=customer_id,
                )
                # Optionally set as default payment method
                stripe.Customer.modify(
                    customer_id,
                    invoice_settings={'default_payment_method': payment_method_id},
                )
                return Response({'success': True, 'message': 'Payment method added.'}, status=status.HTTP_200_OK)
            except stripe.error.StripeError as e:
                return Response({'success': False, 'message': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response({'success': False, 'message': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


# class PaymentMethodViewSet(viewsets.ModelViewSet):
#     serializer_class = PaymentMethodSerializer
#     permission_classes = [permissions.IsAuthenticated]
#     def get_queryset(self):
#         return PaymentMethod.objects.filter(user=self.request.user).order_by('-created_at')
#
#     def perform_create(self, serializer):
#         serializer.save(user=self.request.user)
#
#     @action(detail=True, methods=['post'])
#     def set_default(self, request, pk=None):
#         payment_method = self.get_object()
#         try:
#             customers = stripe.Customer.list(email=request.user.email, limit=1)
#             if not customers or not customers.data:
#                 return Response({"error": "No Stripe customer found for this user."}, status=status.HTTP_400_BAD_REQUEST)
#             customer_id = customers.data[0].id
#             StripeService.update_default_payment_method(
#                 customer_id=customer_id,
#                 payment_method_id=payment_method.stripe_payment_method_id
#             )
#             with transaction.atomic():
#                 PaymentMethod.objects.filter(user=request.user).update(is_default=False)
#                 payment_method.is_default = True
#                 payment_method.save()
#             return Response({"message": "Payment method set as default."}, status=status.HTTP_200_OK)
#         except stripe.error.StripeError as e:
#             return Response({"error": f"Stripe error: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)
#         except Exception as e:
#             return Response({"error": f"An error occurred: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
#
#     def destroy(self, request, *args, **kwargs):
#         payment_method = self.get_object()
#         try:
#             stripe.PaymentMethod.detach(payment_method.stripe_payment_method_id)
#             payment_method.delete()
#             return Response(status=status.HTTP_204_NO_CONTENT)
#         except stripe.error.StripeError as e:
#             return Response({"error": f"Stripe error: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)
#         except Exception as e:
#             return Response({"error": f"An error occurred: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])  # ✅ This ensures request.data is parsed correctly
@permission_classes([IsAuthenticated])
def create_checkout_session(request, *args, **kwargs):
    """
    Creates a Stripe Checkout Session for a selected subscription plan.
    Accepts: { "plan": "monthly" | "weekly" | "yearly" }
    """
    plan_key = request.data.get('plan')  # ✅ This will now work properly

    # Pricing map
    price_map = {
        'monthly': {
            'name': 'Monthly Plan',
            'amount': 49900,
            'interval': 'month',
            'currency': 'inr',
        },
        'weekly': {
            'name': 'Weekly Plan',
            'amount': 14900,
            'interval': 'week',
            'currency': 'inr',
        },
        'yearly': {
            'name': 'Yearly Plan',
            'amount': 499900,
            'interval': 'year',
            'currency': 'inr',
        },
    }

    if plan_key not in price_map:
        return HttpResponseBadRequest('Invalid or missing plan.')

    plan = price_map[plan_key]

    try:
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            mode='subscription',
            line_items=[{
                'price_data': {
                    'currency': plan['currency'],
                    'unit_amount': plan['amount'],
                    'recurring': {'interval': plan['interval']},
                    'product_data': {'name': plan['name']},
                },
                'quantity': 1,
            }],
            customer_email=request.user.email,
            success_url='http://localhost:5173/payment-success?session_id={CHECKOUT_SESSION_ID}',
            cancel_url='http://localhost:5173/payment-cancel',
        )

        return JsonResponse({ 'url': session.url })

    except Exception as e:
        return HttpResponseBadRequest(str(e))
    
@api_view(['POST'])
@permission_classes([AllowAny])
def stripe_webhook(request):
    # Handle Stripe webhook events here
    return JsonResponse({'status': 'ok'})