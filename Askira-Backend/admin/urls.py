from django.urls import path
from .views import (
    AdminUserAPIView,
    DeleteUserAPIView,
    AdminChatSessionsAPIView,
    AdminDashboardAPIView,
    StaticPageListCreateAPIView,
    StaticPageDetailAPIView,
    AdminReportsAPIView,
    AdminLoginAPIView
)
from .forum_views import (
    AdminForumReportsAPIView,
    AdminForumContentAPIView,
    AdminUserBanAPIView
)
from .chat_views import (
    AdminChatMonitoringAPIView,
    AdminAIParametersAPIView,
    AdminChatSessionsDetailAPIView,
    AdminAIChatLogsAPIView
)
from rest_framework_simplejwt.views import TokenRefreshView
from .auth_views import AdminTokenObtainPairView

app_name = 'admin-api'

urlpatterns = [
    # API endpoints for the AdminUserAPIView
    path('login/', AdminLoginAPIView.as_view(), name='admin-login'),
    path('users/', AdminUserAPIView.as_view(), name='admin-users'),
    path('users/delete/<int:pk>/', DeleteUserAPIView.as_view(), name='delete-users'),

    # Chat sessions management endpoints 
    path('chat-sessions/', AdminChatSessionsAPIView.as_view(), name='admin-chat-sessions'),
    path('chat-sessions/<str:session_id>/', AdminChatSessionsAPIView.as_view(), name='admin-chat-session-detail'),
    path('chat-sessions/<str:session_id>/detail/', AdminChatSessionsDetailAPIView.as_view(),
         name='admin-chat-session-messages'),

    # Chat monitoring endpoints
    path('chat-monitoring/', AdminChatMonitoringAPIView.as_view(), name='admin-chat-monitoring'),
    path('chat-monitoring/<int:message_id>/', AdminChatMonitoringAPIView.as_view(), name='admin-chat-message-flag'),
    path('ai-parameters/', AdminAIParametersAPIView.as_view(), name='admin-ai-parameters'),

    # AI chat logs endpoint
    path('ai-chat-logs/', AdminAIChatLogsAPIView.as_view(), name='admin-ai-chat-logs'),

    # Dashboard data endpoint
    path('dashboard/', AdminDashboardAPIView.as_view(), name='admin-dashboard'),

    # Static pages management endpoints
    path('static-pages/', StaticPageListCreateAPIView.as_view(), name='static-pages-list'),
    path('static-pages/<int:pk>/', StaticPageDetailAPIView.as_view(), name='static-page-detail'),

    # Reports endpoints
    path('reports/', AdminReportsAPIView.as_view(), name='admin-reports'),

    # Forum moderation endpoints
    path('forum/reports/', AdminForumReportsAPIView.as_view(), name='admin-forum-reports'),
    path('forum/reports/<int:report_id>/', AdminForumReportsAPIView.as_view(), name='admin-forum-report-detail'),
    path('forum/content/', AdminForumContentAPIView.as_view(), name='admin-forum-content'),
    path('forum/content/<int:content_id>/', AdminForumContentAPIView.as_view(), name='admin-forum-content-detail'),
    path('forum/bans/', AdminUserBanAPIView.as_view(), name='admin-forum-bans'),
    path('forum/bans/<int:ban_id>/', AdminUserBanAPIView.as_view(), name='admin-forum-ban-detail'),

    # JWT Authentication endpoints
    path('auth/token/', AdminTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
