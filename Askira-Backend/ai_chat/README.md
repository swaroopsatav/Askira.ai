# AI Chat Assistant Module

This module provides an AI-powered chat interface using OpenAI's GPT API to assist students with study techniques, focus-building, and time management.

## Features

- Minimalistic and distraction-free chat interface
- Friendly animated avatar
- Smooth chat animations and interactive text bubbles
- Easy-to-use text input with send button
- AI-driven assistance for study techniques, focus-building, and time management
- Context-aware responses
- Smart questioning approach to enhance critical thinking
- Step-by-step homework guidance
- Motivational support and mindfulness exercises
- Email summary after chat completion

## API Endpoints

### List/Create Chats
- **GET /api/ai/chat/chats/** - List all chats for the authenticated user
- **POST /api/ai/chat/chats/** - Create a new chat

### Chat Details
- **GET /api/ai/chat/chats/{id}/** - Get chat details
- **PATCH /api/ai/chat/chats/{id}/** - Update chat (e.g., mark as completed)
- **DELETE /api/ai/chat/chats/{id}/** - Delete a chat

### Messages
- **POST /api/ai/chat/chats/{chat_id}/messages/** - Send a new message to a chat

## Models

### Chat
- `user`: ForeignKey to User
- `title`: CharField (default: 'New Chat')
- `created_at`: DateTimeField (auto-created)
- `updated_at`: DateTimeField (auto-updated)
- `is_completed`: BooleanField (default: False)
- `email_sent`: BooleanField (default: False)

### ChatMessage
- `chat`: ForeignKey to Chat
- `role`: CharField (choices: 'user', 'assistant')
- `content`: TextField
- `created_at`: DateTimeField (auto-created)
- `metadata`: JSONField (for additional data like model used, tokens, etc.)

## Setup

1. Add `ai_chat` to your `INSTALLED_APPS` in settings.py
2. Include the URLs in your main urls.py:
   ```python
   path('api/ai/chat/', include('ai_chat.urls')),
   ```
3. Set up your OpenAI API key in settings:
   ```python
   OPENAI_API_KEY = 'your-api-key-here'
   ```
4. Configure email settings in settings.py for chat summary emails

## Dependencies

- Django
- Django REST Framework
- OpenAI Python package
- Django REST Framework Simple JWT (for authentication)

## Frontend Integration

For the frontend, you'll need to implement a chat interface that:
1. Authenticates the user
2. Lists existing chats
3. Allows creating new chats
4. Shows message history
5. Sends new messages and displays responses
6. Handles chat completion

Example frontend implementation is not included but should be built using modern web technologies with a focus on accessibility and mobile responsiveness.
