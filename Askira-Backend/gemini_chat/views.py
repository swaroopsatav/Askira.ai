"""
Views for Gemini chat functionality.
"""
import uuid
import os
import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.conf import settings
from django.core.cache import cache
from django.core.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.throttling import UserRateThrottle
from rest_framework.authentication import TokenAuthentication, SessionAuthentication

from .models import ChatSession, ChatMessage

import google.generativeai as genai
from google.api_core.exceptions import (
    GoogleAPIError, 
    ResourceExhausted,
    InvalidArgument,
    PermissionDenied
)

from core.utils.rate_limiter import rate_limited

logger = logging.getLogger(__name__)

# Configure Gemini
try:
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    logger.info(f"GEMINI_API_KEY loaded: {'*' * 8 + gemini_api_key[-4:] if gemini_api_key else 'Not found'}")
    
    if not gemini_api_key:
        logger.error("GEMINI_API_KEY environment variable is not set")
        model = None
    else:
        genai.configure(api_key=gemini_api_key)
        logger.info("Successfully configured Gemini API")
        
        # Test the model initialization
        model = genai.GenerativeModel("models/gemini-2.0-flash")
        logger.info("Successfully initialized Gemini model")
        
except Exception as e:
    logger.exception("Failed to initialize Gemini model")
    model = None

class ChatThrottle(UserRateThrottle):
    scope = 'chat'
    rate = '10/minute'

class EmailChatTranscriptView(APIView):
    def post(self, request, *args, **kwargs):
        session_id = request.data.get('session_id')
        user_email = request.data.get('email')

        if not session_id:
            return Response({'error': 'session_id is required.'}, status=status.HTTP_400_BAD_REQUEST)

        # Get the chat session
        chat_session = get_object_or_404(ChatSession, session_id=session_id)

        # Check if the chat session belongs to a user and if that user is the authenticated user
        if chat_session.user and request.user.is_authenticated:
            if chat_session.user.id != request.user.id:
                return Response({'error': 'You do not have permission to access this chat session'}, 
                               status=status.HTTP_403_FORBIDDEN)

        # If no email is provided, try to use the authenticated user's email
        if not user_email and request.user.is_authenticated:
            user_email = request.user.email

        # If still no email, check if the chat session has an associated user
        if not user_email and chat_session.user:
            user_email = chat_session.user.email

        if not user_email:
            return Response({'error': 'Email is required.'}, status=status.HTTP_400_BAD_REQUEST)

        messages = ChatMessage.objects.filter(session__session_id=session_id).order_by('timestamp')

        # --- HTML transcript formatting ---
        def render_html_transcript(messages):
            # Add a style block for better formatting
            style = """
            <style>
              body, div { font-family: Arial, sans-serif; font-size: 15px; color: #222; }
              table { border-collapse: collapse; margin: 1em 0; width: 100%; }
              th, td { border: 1px solid #bbb; padding: 8px 12px; text-align: left; }
              th { background: #f5f5f5; }
              pre, code { background: #f8f9fa; border-radius: 4px; padding: 0.75em; font-family: monospace; }
              .sender { font-weight: bold; margin-right: 0.5em; }
              .msg-block { margin-bottom: 1em; }
            </style>
            """
            html = [style, '<div>']
            for msg in messages:
                sender = escape(msg.sender.capitalize())
                content = msg.message

                # If the content contains HTML tags, don't escape, just wrap
                if re.search(r'<(table|b|i|u|pre|code|strong|em|span|div|p)[\\s>]', content):
                    html.append(f'<div class=\"msg-block\"><span class=\"sender\">{sender}:</span>{content}</div>')
                else:
                    # Render code blocks
                    def code_block_repl(match):
                        return f'<pre><code>{escape(match.group(1))}</code></pre>'
                    content = re.sub(r'```([\\s\\S]*?)```', code_block_repl, content)
                    # Render markdown tables
                    def table_repl(match):
                        table_md = match.group(0)
                        lines = [l.strip() for l in table_md.strip().split('\\n') if l.strip()]
                        if len(lines) < 2:
                            return f'<pre>{escape(table_md)}</pre>'
                        header = [escape(cell.strip()) for cell in lines[0].strip('|').split('|')]
                        body_lines = lines[2:]
                        html_table = ['<table>']
                        html_table.append('<thead><tr>' + ''.join(f'<th>{cell}</th>' for cell in header) + '</tr></thead>')
                        html_table.append('<tbody>')
                        for line in body_lines:
                            cells = [escape(cell.strip()) for cell in line.strip('|').split('|')]
                            if len(cells) == len(header):
                                html_table.append('<tr>' + ''.join(f'<td>{cell}</td>' for cell in cells) + '</tr>')
                        html_table.append('</tbody></table>')
                        return ''.join(html_table)
                    content = re.sub(r'((?:^\s*\|.*\n)+^\s*\|?\s*[-:| :]*\n(?:^\s*\|.*\n?)+)', table_repl, content, flags=re.MULTILINE)
                    # Render paragraphs
                    paragraphs = [p.strip() for p in re.split(r'\\n{2,}', content) if p.strip()]
                    for para in paragraphs:
                        html.append(f'<div class=\"msg-block\"><span class=\"sender\">{sender}:</span><span style=\"white-space:pre-line\">{escape(para)}</span></div>')
            html.append('</div>')
            return ''.join(html)

        def convert_pre_markdown_tables(content):
            def pre_repl(match):
                inner = match.group(1)
                # Check if it's a markdown table
                if re.match(r'^\s*\|.*\|\s*\n\s*\|[-:| ]+\|\s*\n', inner):
                    # Convert markdown table to HTML table
                    lines = [l.strip() for l in inner.strip().split('\n') if l.strip()]
                    header = [escape(cell.strip()) for cell in lines[0].strip('|').split('|')]
                    body_lines = lines[2:]
                    html_table = ['<table border="1" cellpadding="6" cellspacing="0" style="border-collapse:collapse;margin:1em 0;">']
                    html_table.append('<thead><tr>' + ''.join(f'<th>{cell}</th>' for cell in header) + '</tr></thead>')
                    html_table.append('<tbody>')
                    for line in body_lines:
                        cells = [escape(cell.strip()) for cell in line.strip('|').split('|')]
                        if len(cells) == len(header):
                            html_table.append('<tr>' + ''.join(f'<td>{cell}</td>' for cell in cells) + '</tr>')
                    html_table.append('</tbody></table>')
                    return ''.join(html_table)
                else:
                    # Otherwise, treat as code
                    return f'<pre><code>{escape(inner)}</code></pre>'
            # Replace <pre>...</pre> blocks
            return re.sub(r'<pre>([\\s\\S]*?)</pre>', pre_repl, content)

        transcript_html = render_html_transcript(messages)
        transcript_text = "\n".join(f"{msg.sender.capitalize()}: {msg.message}" for msg in messages)

        try:
            send_mail(
                subject="Your Chat Transcript",
                message=transcript_text,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user_email],
                html_message=transcript_html
            )
            return Response({'message': 'Transcript sent successfully!'})
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class StartChatSessionView(APIView):
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get(self, request, *args, **kwargs):
        try:
            session_id = str(uuid.uuid4())
            study_session_id = request.query_params.get('study_session_id')
            study_challenge_id = request.query_params.get('study_challenge_id')

            # Create a new chat session
            chat_session = ChatSession.objects.create(
                session_id=session_id,
                user=request.user  # Requires authentication
            )

            # Optional: Associate with study session if provided
            if study_session_id:
                try:
                    from progress.models import StudySession
                    study_session = StudySession.objects.get(id=study_session_id, user=request.user)
                    study_session.gemini_chat_sessions.add(chat_session)
                except Exception as e:
                    logger.warning(f"Could not associate with study session {study_session_id}: {str(e)}")

            # Optional: Associate with study challenge if provided
            if study_challenge_id:
                try:
                    from progress.models import StudyChallenge
                    study_challenge = StudyChallenge.objects.get(id=study_challenge_id, user=request.user)
                    study_challenge.gemini_chat_sessions.add(chat_session)
                except Exception as e:
                    logger.warning(f"Could not associate with study challenge {study_challenge_id}: {str(e)}")

            return Response({
                'session_id': chat_session.session_id,
                'status': 'Session started successfully',
                'created_at': chat_session.created_at.isoformat(),
                'user_id': request.user.id
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            logger.error(f"Error starting chat session: {str(e)}", exc_info=True)
            return Response(
                {'error': f'Failed to start chat session: {str(e)}'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


def rate_limited_method(method):
    """Decorator to apply rate limiting to class methods."""
    @rate_limited('gemini_chat', rate='10/m')
    def wrapped(request, *args, **kwargs):
        # The first argument is the instance (self)
        return method(request, *args, **kwargs)
    return wrapped

class GeminiChatView(APIView):
    """
    API endpoint for Gemini chat functionality.
    """
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_classes = [ChatThrottle]
    
    @rate_limited_method
    def post(self, request, *args, **kwargs):
        """
        Handle chat messages with rate limiting and error handling.
        """
        try:
            message = request.data.get('message', '').strip()
            session_id = request.data.get('session_id')
            
            if not message:
                return Response(
                    {'error': 'Message cannot be empty'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if not session_id:
                return Response(
                    {'error': 'Session ID is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Get or create chat session
            try:
                chat_session = ChatSession.objects.get(session_id=session_id, user=request.user)
            except ChatSession.DoesNotExist:
                return Response(
                    {'error': 'Invalid session ID'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Update last activity
            chat_session.save(update_fields=['last_activity'])
            
            if not model:
                return Response(
                    {'error': 'Chat service is currently unavailable'},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )
            
            try:
                # Start a new chat with Gemini
                chat = model.start_chat(history=[])
                
                # Send message to Gemini
                response = chat.send_message(message)
                
                # Save the message to the database
                ChatMessage.objects.create(
                    session=chat_session,
                    sender='user',
                    message=message
                )
                
                assistant_message = ChatMessage.objects.create(
                    session=chat_session,
                    sender='model',
                    message=response.text
                )
                
                return Response({
                    'reply': response.text,
                    'message_id': str(assistant_message.id),
                    'timestamp': assistant_message.timestamp.isoformat()
                })
                
            except ResourceExhausted:
                return Response(
                    {'error': 'Rate limit exceeded. Please try again later.'},
                    status=status.HTTP_429_TOO_MANY_REQUESTS
                )
            except (GoogleAPIError, InvalidArgument) as e:
                logger.error(f"Gemini API error: {str(e)}")
                return Response(
                    {'error': 'Error processing your request. Please try again.'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
            except PermissionDenied:
                return Response(
                    {'error': 'Authentication failed with the AI service'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
        except Exception as e:
            logger.exception("Unexpected error in Gemini chat")
            return Response(
                {'error': f'An unexpected error occurred: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class CompleteChatSessionView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, *args, **kwargs):
        session_id = request.data.get('session_id')
        user_email = request.data.get('email')
        if not session_id:
            return Response({'error': 'session_id is required.'}, status=status.HTTP_400_BAD_REQUEST)
        chat_session = get_object_or_404(ChatSession, session_id=session_id)
        if chat_session.user and request.user.is_authenticated:
            if chat_session.user.id != request.user.id:
                return Response({'error': 'You do not have permission to access this chat session'}, status=status.HTTP_403_FORBIDDEN)
        chat_session.completed = True
        chat_session.save()
        # Email logic (reuse from EmailChatTranscriptView)
        if not user_email and request.user.is_authenticated:
            user_email = request.user.email
        if not user_email and chat_session.user:
            user_email = chat_session.user.email
        if not user_email:
            return Response({'error': 'Email is required.'}, status=status.HTTP_400_BAD_REQUEST)
        messages = ChatMessage.objects.filter(session__session_id=session_id).order_by('timestamp')
        transcript = "\n".join(f"{msg.sender.capitalize()}: {msg.message}" for msg in messages)
        try:
            send_mail(
                subject="Your Chat Transcript",
                message=transcript,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user_email]
            )
            return Response({'message': 'Chat marked as completed and transcript sent successfully!'})
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
