from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from django.utils import timezone
from datetime import timedelta
from .models import Challenge, UserChallenge, ChallengeProgress, StudySession
from .serializers import (
    ChallengeSerializer, 
    UserChallengeSerializer,
    StudySessionSerializer,
    ChallengeProgressSerializer
)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
@authentication_classes([SessionAuthentication, TokenAuthentication])
def get_active_challenges(request):
    """
    Get all active challenges for the current user
    """
    try:
        # Get all active user challenges
        user_challenges = UserChallenge.objects.filter(
            user=request.user,
            completed=False
        ).select_related('challenge')
        
        # Get the challenges
        challenges = [uc.challenge for uc in user_challenges]
        
        # Add context for serializer methods
        context = {'request': request}
        serializer = ChallengeSerializer(challenges, many=True, context=context)
        
        return Response({
            'status': 'success',
            'data': serializer.data
        })
        
    except Exception as e:
        return Response({
            'status': 'error',
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
@authentication_classes([SessionAuthentication, TokenAuthentication])
def get_study_report(request):
    """
    Get a study report for the current user
    """
    try:
        # Get user's study sessions
        study_sessions = StudySession.objects.filter(user=request.user)
        
        # Calculate total study time
        total_study_time = sum(session.duration_minutes for session in study_sessions)
        
        # Get user's challenges
        user_challenges = UserChallenge.objects.filter(user=request.user)
        
        # Calculate challenge stats
        completed_challenges = user_challenges.filter(completed=True).count()
        active_challenges = user_challenges.filter(completed=False).count()
        
        # Get recent activity
        thirty_days_ago = timezone.now().date() - timedelta(days=30)
        recent_sessions = study_sessions.filter(date__gte=thirty_days_ago)
        
        # Calculate daily average for the last 30 days
        if recent_sessions.exists():
            days_with_sessions = len(set(session.date for session in recent_sessions))
            daily_average = total_study_time / days_with_sessions if days_with_sessions > 0 else 0
        else:
            daily_average = 0
        
        # Prepare response
        response_data = {
            'total_study_time_minutes': total_study_time,
            'total_sessions': study_sessions.count(),
            'completed_challenges': completed_challenges,
            'active_challenges': active_challenges,
            'daily_average_minutes': round(daily_average, 1),
            'recent_activity': StudySessionSerializer(recent_sessions.order_by('-date')[:5], many=True).data,
            'active_challenges_data': UserChallengeSerializer(
                user_challenges.filter(completed=False).select_related('challenge'), 
                many=True
            ).data
        }
        
        return Response({
            'status': 'success',
            'data': response_data
        })
        
    except Exception as e:
        return Response({
            'status': 'error',
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
