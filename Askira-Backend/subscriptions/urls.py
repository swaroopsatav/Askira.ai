"""
URL patterns for the subscriptions app.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from .analytics_views import SubscriptionAnalyticsView
from .dashboard_views import SubscriptionDashboardView
from .payment_reports import PaymentFailuresRefundsReportView
from .views import SubscriptionFeatureViewSet, PaymentViewSet, PaymentMethodViewSet
from .plan_comparison_views import PlanComparisonView
from .admin_views import (
    SubscriptionAdminListView, SubscriptionAdminDetailView,
    SubscriptionAdminUpdateView, SubscriptionAdminCreateView,
    PaymentAdminListView, PaymentAdminDetailView
)

router = DefaultRouter()
router.register(r'plans', views.PlanViewSet)
router.register(r'subscriptions', views.SubscriptionViewSet, basename='subscription')
router.register(r'coupons', views.CouponViewSet)
router.register(r'payments', PaymentViewSet, basename='payment')
router.register(r'payment-methods', PaymentMethodViewSet, basename='payment-method')
router.register(r'subscription-features', SubscriptionFeatureViewSet, basename='subscription-feature')

urlpatterns = [
    path('', include(router.urls)),
    path('checkout/', views.CheckoutSessionView.as_view(), name='checkout-session'),
    path('webhook/', views.StripeWebhookView.as_view(), name='stripe-webhook'),
    path('analytics/', SubscriptionAnalyticsView.as_view(), name='subscription-analytics'),
    path('dashboard/', SubscriptionDashboardView.as_view(), name='subscription-dashboard'),
    path('plans/compare/', PlanComparisonView.as_view(), name='plan-comparison'),
    path('payment-reports/failures-refunds/', PaymentFailuresRefundsReportView.as_view(), name='payment-failures-refunds-report'),

    # Admin-specific views for managing subscriptions and payments
    path('admin/subscriptions/', SubscriptionAdminListView.as_view(), name='subscription-admin-list'),
    path('admin/subscriptions/create/', SubscriptionAdminCreateView.as_view(), name='subscription-admin-create'),
    path('admin/subscriptions/<int:pk>/', SubscriptionAdminDetailView.as_view(), name='subscription-admin-detail'),
    path('admin/subscriptions/<int:pk>/update/', SubscriptionAdminUpdateView.as_view(), name='subscription-admin-update'),
    path('admin/payments/', PaymentAdminListView.as_view(), name='payment-admin-list'),
    path('admin/payments/<uuid:pk>/', PaymentAdminDetailView.as_view(), name='payment-admin-detail'),

    path('checkout/session', views.create_checkout_session, name='create_checkout_session'),
    path('webhooks/stripe/', views.stripe_webhook, name='stripe_webhook'),
    # path('subscriptions/payment-methods/', PaymentMethodViewSet.as_view(), name='add-payment-method'),
]