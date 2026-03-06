import json
import logging
import traceback
from django.core.exceptions import ValidationError
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from openai import OpenAI, OpenAIError
import os

# Configure logger at module level
logger = logging.getLogger(__name__)

# Initialize OpenAI client
try:
    api_key = os.environ.get('OPENAI_API_KEY')
    if not api_key:
        error_msg = "OPENAI_API_KEY environment variable is not set"
        logger.error(error_msg)
        raise ValueError(error_msg)

    if not api_key.startswith('sk-'):
        error_msg = "Invalid OpenAI API key format. API keys should start with 'sk-'"
        logger.error(error_msg)
        raise ValueError(error_msg)

    client = OpenAI(
        api_key=api_key,
        organization=None,
        timeout=30,
        max_retries=3,
    )

    # Test the connection
    try:
        models = client.models.list()
        logger.info("Successfully connected to OpenAI API")
        logger.debug(f"Available models: {[m.id for m in models.data]}")
    except OpenAIError as test_error:
        error_msg = f"Failed to connect to OpenAI API: {str(test_error)}"
        logger.error(error_msg)
        logger.debug(f"API Key used: {api_key[:4]}... (truncated for security)")
        raise ConnectionError(error_msg) from test_error

except Exception as e:
    error_msg = f"Failed to initialize OpenAI client: {str(e)}"
    logger.error(error_msg, exc_info=True)
    client = None  # Set client to None if initialization fails
    # Don't raise here to allow the server to start without OpenAI

from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_protect
from django.utils.decorators import method_decorator

from .models import Chat, ChatMessage
from .serializers import (
    ChatSerializer,
    ChatCreateSerializer,
    MessageCreateSerializer,
    ChatMessageSerializer
)

class ChatViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = ChatSerializer

    @method_decorator(ensure_csrf_cookie)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def get_queryset(self):
        return Chat.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.action == 'create':
            return ChatCreateSerializer
        return super().get_serializer_class()

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        chat = self.get_object()
        chat.is_completed = True
        chat.save()
        self.send_chat_summary(chat)
        return Response({'status': 'chat completed'})

    def send_chat_summary(self, chat):
        if chat.email_sent:
            return False

        subject = settings.AI_CHAT_SETTINGS['EMAIL_SUBJECT'].format(chat_title=chat.title)
        context = {
            'chat': chat,
            'messages': chat.messages.all(),
            'site_name': settings.SITE_NAME
        }

        try:
            message = render_to_string('ai_chat/email/chat_summary.html', context)
            send_mail(
                subject=subject,
                message='',
                from_email=settings.AI_CHAT_SETTINGS['EMAIL_FROM'],
                recipient_list=[chat.user.email],
                html_message=message,
                fail_silently=False,
            )
            chat.email_sent = True
            chat.save()
            return True
        except Exception as e:
            logger = logging.getLogger(__name__)
            logger.error(f"Failed to send chat summary email: {str(e)}")
            return False

class MessageView(APIView):
    permission_classes = [IsAuthenticated]

    @method_decorator(csrf_protect)
    def dispatch(self, *args, **kwargs):
        request = args[0]
        logger = logging.getLogger(__name__)
        logger.info(f"[MessageView] {request.method} request to {request.path}")
        response = super().dispatch(*args, **kwargs)
        response['Access-Control-Allow-Origin'] = 'http://localhost:5173'
        response['Access-Control-Allow-Credentials'] = 'true'
        response['Access-Control-Allow-Headers'] = 'X-Requested-With, Content-Type, Accept, X-CSRFToken, Authorization'
        response['Access-Control-Allow-Methods'] = 'GET, POST, PUT, PATCH, DELETE, OPTIONS'
        return response

    def post(self, request, chat_id, *args, **kwargs):
        logger = logging.getLogger(__name__)

        try:
            chat = Chat.objects.get(id=chat_id, user=request.user)
        except Chat.DoesNotExist:
            return Response({'error': 'Chat not found'}, status=status.HTTP_404_NOT_FOUND)

        try:
            if request.content_type == 'application/json':
                data = json.loads(request.body.decode('utf-8'))
            else:
                data = request.data.dict()

            content = data.get('content', '').strip()
            if not content:
                return Response({'error': 'Empty content', 'details': {'content': ['Message content cannot be empty.']}}, status=status.HTTP_400_BAD_REQUEST)

            data['content'] = content
            data['metadata'] = data.get('metadata', {})
            serializer = MessageCreateSerializer(data=data, context={'request': request})

            if not serializer.is_valid():
                return Response({'error': 'Invalid message data', 'details': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

            user_message = serializer.save(chat=chat, role='user', metadata=data.get('metadata', {}))

            try:
                ai_response = self.get_ai_response(chat)
            except RuntimeError as e:
                logger.error(f"[MessageView] Failed to get AI response: {str(e)}")
                return Response({'error': 'AI response error', 'details': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

            ai_message = ChatMessage.objects.create(
                chat=chat,
                role='assistant',
                content=ai_response,
                metadata={'model': settings.AI_CHAT_SETTINGS.get('DEFAULT_MODEL', 'gpt-4o')}
            )

            chat.updated_at = timezone.now()
            chat.save()

            return Response({
                'user_message': ChatMessageSerializer(user_message).data,
                'ai_message': ChatMessageSerializer(ai_message).data
            })

        except Exception as e:
            logger.error(f"Error in MessageView.post: {str(e)}")
            logger.error(f"Stack trace: {traceback.format_exc()}")
            return Response({'error': 'Failed to process your message', 'details': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def get_ai_response(self, chat):
        logger = logging.getLogger(__name__)
        model = settings.AI_CHAT_SETTINGS.get('DEFAULT_MODEL', 'gpt-4o')
        temperature = float(settings.AI_CHAT_SETTINGS.get('TEMPERATURE', 0.7))
        max_tokens = int(settings.AI_CHAT_SETTINGS.get('MAX_TOKENS', 1000))

        if not settings.OPENAI_API_KEY:
            raise ValueError("OpenAI API key is not configured")

        messages = chat.messages.all().order_by('created_at')
        conversation = [{'role': msg.role, 'content': msg.content} for msg in messages]

        if not any(msg['role'] == 'system' for msg in conversation):
            conversation.insert(0, {
                'role': 'system',
                'content': settings.AI_CHAT_SETTINGS.get('SYSTEM_PROMPT', 'You are a helpful AI assistant.')
            })

        try:
            response = client.chat.completions.create(
                model=model,
                messages=conversation,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content.strip()

        except Exception as e:
            logger.error("OpenAI API error", exc_info=True)
            error_details = str(e)
            if "invalid api key" in error_details.lower():
                raise RuntimeError("OpenAI API key is invalid or unauthorized.")
            elif "rate limit" in error_details.lower():
                raise RuntimeError("OpenAI API rate limit exceeded.")
            elif "service unavailable" in error_details.lower():
                raise RuntimeError("OpenAI service is currently unavailable.")
            else:
                raise RuntimeError(f"OpenAI API error: {error_details}")
