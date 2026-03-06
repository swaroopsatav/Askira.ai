from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_nested import routers
from .views import (
    ForumCategoryViewSet, ThreadViewSet, ReplyViewSet,
    ReportViewSet, UserBanViewSet, StudyGroupViewSet,
    StudyGroupMembershipViewSet, StudyGroupPostViewSet,
    StudyGroupCommentViewSet, StudyGroupResourceViewSet,
    StudyGroupEventViewSet, StudyGroupEventAttendeeViewSet,
    DiscussionBoardViewSet, TopicViewSet, PostViewSet
)
from .chat_moderation_views import (
    view_chat_history, flag_chat_message, unflag_chat_message
)
from .gemini_chat_moderation_views import (
    view_gemini_chat_history, flag_gemini_chat_message, unflag_gemini_chat_message
)
from .search import SearchThreadsView


# ✅ Main router
router = DefaultRouter()
router.register(r'categories', ForumCategoryViewSet, basename='forumcategory')
router.register(r'threads', ThreadViewSet, basename='thread')
router.register(r'replies', ReplyViewSet, basename='reply')
router.register(r'reports', ReportViewSet)
router.register(r'bans', UserBanViewSet)
router.register(r'boards', DiscussionBoardViewSet, basename='boards')

# Flat routes for study group features
router.register(r'study-group-memberships', StudyGroupMembershipViewSet)
router.register(r'study-group-posts', StudyGroupPostViewSet)
router.register(r'study-group-comments', StudyGroupCommentViewSet)
router.register(r'study-group-resources', StudyGroupResourceViewSet)
router.register(r'study-group-events', StudyGroupEventViewSet)
router.register(r'study-group-event-attendees', StudyGroupEventAttendeeViewSet)


# ✅ Nested router under 'boards'
boards_router = routers.NestedSimpleRouter(router, r'boards', lookup='board')
boards_router.register(r'study-groups', StudyGroupViewSet, basename='board-study-groups')
boards_router.register(r'topics', TopicViewSet, basename='board-topics')

# ✅ Nested router under 'topics'
topics_router = routers.NestedSimpleRouter(boards_router, r'topics', lookup='topic')
topics_router.register(r'posts', PostViewSet, basename='topic-posts')


# ✅ URL patterns
app_name = 'forum'

urlpatterns = [
    path('', include(router.urls)),
    path('', include(boards_router.urls)),
    path('', include(topics_router.urls)),

    path('search/', SearchThreadsView.as_view(), name='search_threads'),

    path('moderation/chat-history/', view_chat_history, name='view_chat_history'),
    path('moderation/flag-chat-message/', flag_chat_message, name='flag_chat_message'),
    path('moderation/unflag-chat-message/', unflag_chat_message, name='unflag_chat_message'),

    # Gemini moderation
    path('moderation/gemini-chat-history/', view_gemini_chat_history, name='view_gemini_chat_history'),
    path('moderation/flag-gemini-chat-message/', flag_gemini_chat_message, name='flag_gemini_chat_message'),
    path('moderation/unflag-gemini-chat-message/', unflag_gemini_chat_message, name='unflag_gemini_chat_message'),
]
