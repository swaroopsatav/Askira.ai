# urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    RegisterView, ProfileView, CustomTokenObtainPairView,
    PasswordResetConfirmView, PasswordResetRequestView, PasswordResetVerifyView,
    EmailVerificationView, ResendVerificationEmailView, LogoutView, UserListView
)
from .views.csrf_views import GetCSRFTokenView
from .views.user_management_views import (
    UserManagementListView, UserCreateView, UserUpdateView, UserDeleteView
)
from .views.user_details_views import (
    UserDetailsView, UserPasswordResetView, UserSubscriptionView
)
from .views.user_moderation_views import (
    UserBanView, UserUnbanView
)
from .views.admin_password_views import (
    AdminPasswordResetView, AdminPasswordChangeView
)
from rest_framework_simplejwt.views import TokenRefreshView
from .social_views import (
    GoogleLoginView, FacebookLoginView, FacebookDisconnectView, SocialAccountsView,
    FacebookPageDataDeletionView
)
from .mfa_views import (
    MFAEnableView, MFAVerifyView, MFADisableView, MFALoginView,
    MFABackupCodesView, MFAQRCodeView, MFAStatusView
)
from .api import SendEmailView

app_name = 'users'

router = DefaultRouter()
router.register(r'profile', ProfileView, basename='user-profile')

urlpatterns = [
    # DRF ViewSet routes
    path('', include(router.urls)),

    path('register/', RegisterView.as_view(), name='user-register'),
    path('login/', CustomTokenObtainPairView.as_view(), name='user-login'),
    path('csrf/', GetCSRFTokenView.as_view(), name='get-csrf-token'),
    path('logout/', LogoutView.as_view(), name='user-logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('password-reset/', PasswordResetRequestView.as_view(), name='password-reset-request'),
    path('password-reset/verify/<str:uidb64>/<str:token>/', PasswordResetVerifyView.as_view(), name='password-reset-verify'),
    path('password-reset/confirm/<str:uidb64>/<str:token>/', PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
    path('verify-email/<str:uidb64>/<str:token>/', EmailVerificationView.as_view(), name='email-verification'),
    path('resend-verification-email/', ResendVerificationEmailView.as_view(), name='resend-verification-email'),
    path('list/', UserListView.as_view(), name='user-list'),

    # Social authentication
    path('login/google/', GoogleLoginView.as_view(), name='google-login'),
    path('login/facebook/', FacebookLoginView.as_view(), name='facebook-login'),
    path('disconnect/facebook/', FacebookDisconnectView.as_view(), name='facebook-disconnect'),
    path('facebook-page-data-deletion/', FacebookPageDataDeletionView.as_view(), name='facebook-page-data-deletion'),
    path('social-accounts/', SocialAccountsView.as_view(), name='social-accounts'),
    path('send-email/', SendEmailView.as_view(), name='send-email'),

    # Multi-Factor Authentication
    path('mfa/enable/', MFAEnableView.as_view(), name='mfa-enable'),
    path('mfa/verify/', MFAVerifyView.as_view(), name='mfa-verify'),
    path('mfa/disable/', MFADisableView.as_view(), name='mfa-disable'),
    path('mfa/login/', MFALoginView.as_view(), name='mfa-login'),
    path('mfa/backup-codes/', MFABackupCodesView.as_view(), name='mfa-backup-codes'),
    path('mfa/qrcode/', MFAQRCodeView.as_view(), name='mfa-qrcode'),
    path('mfa/status/', MFAStatusView.as_view(), name='mfa-status'),

    # User details management
    path('details/', UserDetailsView.as_view(), name='user-details'),
    path('password/change/', UserPasswordResetView.as_view(), name='user-password-change'),
    path('subscription/', UserSubscriptionView.as_view(), name='user-subscription'),

    # User management for administrators
    path('management/', UserManagementListView.as_view(), name='user_management_list'),
    path('management/create/', UserCreateView.as_view(), name='user_create'),
    path('management/<int:pk>/update/', UserUpdateView.as_view(), name='user_update'),
    path('management/<int:pk>/delete/', UserDeleteView.as_view(), name='user_delete'),

    # User moderation (ban/unban)
    path('management/<int:pk>/ban/', UserBanView.as_view(), name='user_ban'),
    path('management/<int:pk>/unban/', UserUnbanView.as_view(), name='user_unban'),

    # Admin password management
    path('management/<int:pk>/reset-password/', AdminPasswordResetView.as_view(), name='admin_password_reset'),
    path('management/<int:pk>/change-password/', AdminPasswordChangeView.as_view(), name='admin_password_change'),
]
