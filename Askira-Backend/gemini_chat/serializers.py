from rest_framework import serializers
from .models import ChatSession, ChatMessage


class ChatSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatSession
        fields = ['session_id', 'created_at']
        read_only_fields = ['session_id', 'created_at']


class ChatMessageSerializer(serializers.ModelSerializer):
    sender_display = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = ChatMessage
        fields = ['session', 'sender', 'sender_display', 'message', 'timestamp']
        read_only_fields = ['timestamp']

    def get_sender_display(self, obj):
        return obj.sender.capitalize()
