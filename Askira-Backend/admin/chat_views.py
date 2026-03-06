from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.conf import settings
from django.shortcuts import get_object_or_404
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
from .permissions import IsAdminUser
from .throttles import AdminRateThrottle
# from chats.models import ChatSession, ChatMessage
import os
import json
import logging

# Set up logging
logger = logging.getLogger(__name__)


class AdminChatMonitoringAPIView(APIView):
    """
    APIView for admin to monitor chat messages and flag inappropriate content.

    GET: List all flagged messages or filter by session_id 
    PUT: Flag/unflag a message by message_id
    """
    permission_classes = [IsAuthenticated, IsAdminUser]
    throttle_classes = [AdminRateThrottle]

    def get(self, request, *args, **kwargs):
        try:
            # Get query parameters
            session_id = request.query_params.get('session_id')
            flagged_only = request.query_params.get('flagged_only', 'true').lower() == 'true'

            # Start with all messages or filter by session
            if session_id:
                messages = ChatMessage.objects.filter(session__session_id=session_id)
            else:
                messages = ChatMessage.objects.all()

            # Filter by flagged status if requested
            if flagged_only:
                messages = messages.filter(is_flagged=True)

            # Order by creation time
            messages = messages.order_by('-created_at')

            # Format the response
            response_data = [
                {
                    'id': message.id,
                    'session_id': message.session.session_id,
                    'sender': message.sender,
                    'message': message.message,
                    'created_at': message.created_at,
                    'is_flagged': message.is_flagged,
                    'flag_reason': message.flag_reason,
                    'flagged_by': message.flagged_by.username if message.flagged_by else None
                }
                for message in messages
            ]

            return Response(response_data)

        except Exception as e:
            logger.error(f"Error in AdminChatMonitoringAPIView.get: {str(e)}")
            return Response(
                {"error": "An error occurred while retrieving messages"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def put(self, request, *args, **kwargs):
        try:
            message_id = kwargs.get('message_id')
            if not message_id:
                return Response({"error": "message_id is required"}, status=status.HTTP_400_BAD_REQUEST)

            message = get_object_or_404(ChatMessage, id=message_id)

            # Update flag status
            flag_action = request.data.get('action')
            flag_reason = request.data.get('reason', '')

            if flag_action == 'flag':
                message.is_flagged = True
                message.flag_reason = flag_reason
                message.flagged_by = request.user
                message.save()
                return Response({
                    'id': message.id,
                    'is_flagged': True,
                    'flag_reason': message.flag_reason,
                    'message': 'Message flagged successfully'
                })
            elif flag_action == 'unflag':
                message.is_flagged = False
                message.flag_reason = None
                message.flagged_by = None
                message.save()
                return Response({
                    'id': message.id,
                    'is_flagged': False,
                    'message': 'Message unflagged successfully'
                })
            else:
                return Response({"error": "Invalid action. Use 'flag' or 'unflag'"}, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            logger.error(f"Error in AdminChatMonitoringAPIView.put: {str(e)}")
            return Response(
                {"error": "An error occurred while updating the message"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class AdminAIParametersAPIView(APIView):
    """
    APIView for admin to view and update AI parameters.

    GET: Retrieve current AI parameters
    PUT: Update AI parameters
    """
    permission_classes = [IsAuthenticated, IsAdminUser]
    throttle_classes = [AdminRateThrottle]

    def get(self, request, *args, **kwargs):
        try:
            # Path to the AI parameters file
            params_file = os.path.join(settings.BASE_DIR, 'config', 'ai_parameters.json')

            # Check if file exists, create with defaults if not
            if not os.path.exists(params_file):
                default_params = {
                    'model': 'gpt-3.5-turbo',
                    'temperature': 0.7,
                    'max_tokens': 1000,
                    'top_p': 1.0,
                    'frequency_penalty': 0.0,
                    'presence_penalty': 0.0,
                    'system_message': 'You are a helpful assistant.'
                }

                # Ensure directory exists
                os.makedirs(os.path.dirname(params_file), exist_ok=True)

                # Write default parameters
                with open(params_file, 'w') as f:
                    json.dump(default_params, f, indent=4)

                return Response(default_params)

            # Read parameters from file
            with open(params_file, 'r') as f:
                parameters = json.load(f)
            return Response(parameters)

        except Exception as e:
            logger.error(f"Error in AdminAIParametersAPIView.get: {str(e)}")
            return Response(
                {"error": "An error occurred while retrieving AI parameters"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def put(self, request, *args, **kwargs):
        try:
            # Path to the AI parameters file
            params_file = os.path.join(settings.BASE_DIR, 'config', 'ai_parameters.json')

            # Ensure directory exists
            os.makedirs(os.path.dirname(params_file), exist_ok=True)

            # Validate input parameters
            required_params = ['model', 'temperature', 'max_tokens', 'system_message']
            missing_params = [param for param in required_params if param not in request.data]
            if missing_params:
                return Response(
                    {"error": f"Missing required parameters: {', '.join(missing_params)}"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Validate numeric parameters
            try:
                temperature = float(request.data.get('temperature', 0.7))
                max_tokens = int(request.data.get('max_tokens', 1000))
                top_p = float(request.data.get('top_p', 1.0))
                frequency_penalty = float(request.data.get('frequency_penalty', 0.0))
                presence_penalty = float(request.data.get('presence_penalty', 0.0))

                # Check ranges
                if not (0 <= temperature <= 2):
                    return Response({"error": "Temperature must be between 0 and 2"},
                                    status=status.HTTP_400_BAD_REQUEST)
                if not (1 <= max_tokens <= 4000):
                    return Response({"error": "max_tokens must be between 1 and 4000"},
                                    status=status.HTTP_400_BAD_REQUEST)
                if not (0 <= top_p <= 1):
                    return Response({"error": "top_p must be between 0 and 1"}, status=status.HTTP_400_BAD_REQUEST)
                if not (-2 <= frequency_penalty <= 2):
                    return Response({"error": "frequency_penalty must be between -2 and 2"},
                                    status=status.HTTP_400_BAD_REQUEST)
                if not (-2 <= presence_penalty <= 2):
                    return Response({"error": "presence_penalty must be between -2 and 2"},
                                    status=status.HTTP_400_BAD_REQUEST)
            except ValueError:
                return Response({"error": "Invalid numeric parameter"}, status=status.HTTP_400_BAD_REQUEST)

            # Create parameters object
            parameters = {
                'model': request.data.get('model'),
                'temperature': temperature,
                'max_tokens': max_tokens,
                'top_p': top_p,
                'frequency_penalty': frequency_penalty,
                'presence_penalty': presence_penalty,
                'system_message': request.data.get('system_message')
            }

            # Write parameters to file
            with open(params_file, 'w') as f:
                json.dump(parameters, f, indent=4)
            return Response(parameters)

        except Exception as e:
            logger.error(f"Error in AdminAIParametersAPIView.put: {str(e)}")
            return Response(
                {"error": "An error occurred while updating AI parameters"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class AdminChatSessionsDetailAPIView(APIView):
    """
    APIView for admin to view detailed chat session messages.

    GET: Retrieve all messages for a specific chat session
    """
    permission_classes = [IsAuthenticated, IsAdminUser]
    throttle_classes = [AdminRateThrottle]

    def get(self, request, *args, **kwargs):
        try:
            session_id = kwargs.get('session_id')
            if not session_id:
                return Response({"error": "session_id is required"}, status=status.HTTP_400_BAD_REQUEST)

            session = get_object_or_404(ChatSession, session_id=session_id)

            # Get all messages for this session
            messages = ChatMessage.objects.filter(session=session).order_by('created_at')

            # Format the response
            response_data = {
                'session_id': session.session_id,
                'user_id': session.user.id if session.user else None,
                'username': session.user.username if session.user else None,
                'created_at': session.created_at,
                'messages': [
                    {
                        'id': message.id,
                        'sender': message.sender,
                        'message': message.message,
                        'created_at': message.created_at,
                        'is_flagged': message.is_flagged,
                        'flag_reason': message.flag_reason
                    }
                    for message in messages
                ]
            }

            return Response(response_data)

        except Exception as e:
            logger.error(f"Error in AdminChatSessionsDetailAPIView.get: {str(e)}")
            return Response(
                {"error": "An error occurred while retrieving chat session details"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class AdminAIChatLogsAPIView(APIView):
    """
    APIView for admin to view AI chat logs.

    GET: Retrieve AI messages with filtering options
    """
    permission_classes = [IsAuthenticated, IsAdminUser]
    throttle_classes = [AdminRateThrottle]

    def get(self, request, *args, **kwargs):
        try:
            # Get query parameters for filtering
            session_id = request.query_params.get('session_id')
            user_id = request.query_params.get('user_id')
            start_date = request.query_params.get('start_date')
            end_date = request.query_params.get('end_date')
            search_query = request.query_params.get('query')

            # Get pagination parameters
            page = int(request.query_params.get('page', 1))
            page_size = int(request.query_params.get('page_size', 20))

            # Start with AI messages only (assuming 'assistant' is how AI messages are identified)
            messages = ChatMessage.objects.filter(
                Q(sender='assistant') | Q(role='assistant')
            ).select_related('session', 'user')

            # Apply filters if provided
            if session_id:
                messages = messages.filter(session__session_id=session_id)

            if user_id:
                messages = messages.filter(session__user_id=user_id)

            if start_date:
                try:
                    start_date = timezone.datetime.strptime(start_date, '%Y-%m-%d').date()
                    messages = messages.filter(created_at__gte=timezone.make_aware(
                        timezone.datetime.combine(start_date, timezone.datetime.min.time())
                    ))
                except ValueError:
                    return Response(
                        {"error": "Invalid start_date format. Use YYYY-MM-DD"},
                        status=status.HTTP_400_BAD_REQUEST
                    )

            if end_date:
                try:
                    end_date = timezone.datetime.strptime(end_date, '%Y-%m-%d').date()
                    messages = messages.filter(created_at__lte=timezone.make_aware(
                        timezone.datetime.combine(end_date, timezone.datetime.max.time())
                    ))
                except ValueError:
                    return Response(
                        {"error": "Invalid end_date format. Use YYYY-MM-DD"},
                        status=status.HTTP_400_BAD_REQUEST
                    )

            if search_query:
                messages = messages.filter(
                    Q(message__icontains=search_query) | Q(content__icontains=search_query)
                )

            # Order by most recent first
            messages = messages.order_by('-created_at')

            # Calculate pagination
            total_count = messages.count()
            total_pages = (total_count + page_size - 1) // page_size

            # Apply pagination
            start_index = (page - 1) * page_size
            end_index = start_index + page_size
            messages = messages[start_index:end_index]

            # Format the response
            response_data = {
                'total_count': total_count,
                'total_pages': total_pages,
                'current_page': page,
                'page_size': page_size,
                'results': [
                    {
                        'id': message.id,
                        'session_id': message.session.session_id,
                        'user_id': message.session.user.id if message.session.user else None,
                        'username': message.session.user.username if message.session.user else None,
                        'sender': message.sender,
                        'role': message.role,
                        'message': message.message,
                        'created_at': message.created_at,
                        'is_flagged': message.is_flagged,
                        'flag_reason': message.flag_reason
                    }
                    for message in messages
                ]
            }

            return Response(response_data)

        except Exception as e:
            logger.error(f"Error in AdminAIChatLogsAPIView.get: {str(e)}")
            return Response(
                {"error": "An error occurred while retrieving AI chat logs"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
