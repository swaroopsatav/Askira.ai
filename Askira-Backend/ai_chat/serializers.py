from rest_framework import serializers
from .models import Chat, ChatMessage
from django.utils import timezone

class ChatMessageSerializer(serializers.ModelSerializer):
    """
    Serializer for chat messages.
    Handles both user and AI messages with proper validation.
    """
    timestamp = serializers.DateTimeField(source='created_at', read_only=True, format='%Y-%m-%d %H:%M:%S')
    
    class Meta:
        model = ChatMessage
        fields = ['id', 'role', 'content', 'metadata', 'timestamp']
        read_only_fields = ['id', 'role', 'metadata', 'timestamp']
        
    def to_representation(self, instance):
        """Customize the output format of the message."""
        representation = super().to_representation(instance)
        # Flatten metadata into the main response if needed
        if 'metadata' in representation and representation['metadata']:
            for key, value in representation['metadata'].items():
                if key not in representation:  # Avoid overwriting existing fields
                    representation[key] = value
        return representation

class ChatSerializer(serializers.ModelSerializer):
    """
    Serializer for chat conversations.
    Includes nested messages and additional metadata.
    """
    messages = ChatMessageSerializer(many=True, read_only=True)
    created_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S')
    updated_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S')
    
    class Meta:
        model = Chat
        fields = [
            'id', 'title', 'created_at', 'updated_at', 
            'is_completed', 'messages', 'metadata'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'messages']
        
    def to_representation(self, instance):
        """Customize the output format of the chat."""
        representation = super().to_representation(instance)
        # Add message count for convenience
        representation['message_count'] = len(representation.get('messages', []))
        return representation

class ChatCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating new chat conversations.
    """
    class Meta:
        model = Chat
        fields = ['title', 'metadata']
        extra_kwargs = {
            'title': {
                'required': False,
                'allow_blank': True,
                'default': 'New Chat'
            },
            'metadata': {
                'required': False,
                'default': {}
            }
        }
        
    def create(self, validated_data):
        """Create a new chat with the current user as owner."""
        user = self.context['request'].user
        chat = Chat.objects.create(user=user, **validated_data)
        return chat
        
    def to_representation(self, instance):
        """Return the chat ID in the response."""
        return {'id': instance.id}

class MessageCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating new chat messages.
    """
    class Meta:
        model = ChatMessage
        fields = ['content', 'metadata']
        extra_kwargs = {
            'content': {
                'required': True,
                'allow_blank': False,
                'error_messages': {
                    'blank': 'Message content cannot be empty.'
                }
            },
            'metadata': {
                'required': False,
                'default': {}
            }
        }
        
    def validate_content(self, value):
        """Validate message content."""
        if not value or not value.strip():
            raise serializers.ValidationError("Message content cannot be empty.")
        return value.strip()
