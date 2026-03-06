from django.urls import path
from . import views
from .api_views import get_active_challenges, get_study_report
from rest_framework.authtoken.views import obtain_auth_token

urlpatterns = [
    # HTML/PDF exports
    path('download/pdf/', views.download_study_history_pdf, name='download_pdf'),
    path('download/word/', views.download_study_history_word, name='download_word'),
    
    # API Endpoints
    path('active-challenges/', get_active_challenges, name='api_active_challenges'),
    path('study-report/', get_study_report, name='api_study_report'),
    
    # Challenge management
    path('challenges/<int:challenge_id>/join/', views.join_challenge, name='join_challenge'),
    path('challenges/<int:user_challenge_id>/progress/', views.mark_progress, name='mark_progress'),
    
    # Authentication
    path('api/token/', obtain_auth_token, name='api_token_auth'),
]
