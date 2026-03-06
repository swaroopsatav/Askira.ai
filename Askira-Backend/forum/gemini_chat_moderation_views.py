import logging
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .moderation import ModerationService
from users.permissions import moderator_required
from gemini_chat.models import ChatMessage, ChatSession
from users.models import User

logger = logging.getLogger(__name__)


@login_required
@moderator_required
def view_gemini_chat_history(request):
    """
    View for moderators to browse and search Gemini AI chat history.
    """
    # Get filter parameters from request
    user_id = request.GET.get('user_id')
    session_id = request.GET.get('session_id')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    flagged_only = request.GET.get('flagged_only') == 'on'
    page = int(request.GET.get('page', 1))

    # Convert date strings to datetime objects if provided
    if start_date:
        try:
            start_date = timezone.datetime.strptime(start_date, '%Y-%m-%d').replace(tzinfo=timezone.utc)
        except ValueError:
            start_date = None
            messages.error(request, "Invalid start date format. Please use YYYY-MM-DD.")

    if end_date:
        try:
            end_date = timezone.datetime.strptime(end_date, '%Y-%m-%d').replace(tzinfo=timezone.utc)
            # Set time to end of day
            end_date = end_date.replace(hour=23, minute=59, second=59)
        except ValueError:
            end_date = None
            messages.error(request, "Invalid end date format. Please use YYYY-MM-DD.")

    # Get chat history using ModerationService 
    success, result = ModerationService.get_gemini_chat_history(
        moderator=request.user,
        user_id=user_id,
        session_id=session_id,
        start_date=start_date,
        end_date=end_date,
        flagged_only=flagged_only,
        page=page
    )

    if not success:
        messages.error(request, f"Error retrieving Gemini chat history: {result}")
        return render(request, 'forum/moderation/gemini_chat_history.html', {
            'error': result
        })

    # Get list of users for the filter dropdown
    users = User.objects.filter(gemini_chat_sessions__isnull=False).distinct().order_by('username')

    # Get list of chat sessions for the filter dropdown
    chat_sessions = ChatSession.objects.filter(messages__isnull=False).distinct().order_by('-created_at')

    context = {
        'messages': result['messages'],
        'total_count': result['total_count'],
        'page': result['page'],
        'total_pages': result['total_pages'],
        'users': users,
        'chat_sessions': chat_sessions,
        'filters': {
            'user_id': user_id,
            'session_id': session_id,
            'start_date': start_date.strftime('%Y-%m-%d') if start_date else '',
            'end_date': end_date.strftime('%Y-%m-%d') if end_date else '',
            'flagged_only': flagged_only
        }
    }

    return render(request, 'forum/moderation/gemini_chat_history.html', context)

@login_required
@moderator_required
@require_POST
def flag_gemini_chat_message(request):
    """
    API endpoint for moderators to flag a Gemini chat message.
    """
    message_id = request.POST.get('message_id')
    flag_reason = request.POST.get('flag_reason', '')
    
    try:
        message = ChatMessage.objects.get(id=message_id)
        message.is_flagged = True
        message.flag_reason = flag_reason
        message.flagged_by = request.user
        message.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Message flagged successfully'
        })
    except ChatMessage.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'Message not found'
        }, status=404)
    except Exception as e:
        logger.error(f"Error flagging Gemini chat message: {str(e)}")
        return JsonResponse({
            'success': False,
            'message': f'Error: {str(e)}'
        }, status=500)

@login_required
@moderator_required
@require_POST
def unflag_gemini_chat_message(request):
    """
    API endpoint for moderators to unflag a Gemini chat message.
    """
    message_id = request.POST.get('message_id')
    
    try:
        message = ChatMessage.objects.get(id=message_id)
        message.is_flagged = False
        message.flag_reason = ''
        message.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Message unflagged successfully'
        })
    except ChatMessage.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'Message not found'
        }, status=404)
    except Exception as e:
        logger.error(f"Error unflagging Gemini chat message: {str(e)}")
        return JsonResponse({
            'success': False,
            'message': f'Error: {str(e)}'
        }, status=500)