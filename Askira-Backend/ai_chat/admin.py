from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe

from .models import Chat, ChatMessage

class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0
    readonly_fields = ('created_at', 'formatted_content')
    fields = ('role', 'formatted_content', 'created_at')
    
    def formatted_content(self, obj):
        return mark_safe(f'<div style="max-height: 100px; overflow: auto; padding: 5px; background: #f5f5f5; border-radius: 3px;">{obj.content}</div>')
    formatted_content.short_description = 'Content'

@admin.register(Chat)
class ChatAdmin(admin.ModelAdmin):
    list_display = ('id', 'user_email', 'title', 'created_at', 'updated_at', 'is_completed', 'email_sent')
    list_filter = ('is_completed', 'email_sent', 'created_at')
    search_fields = ('user__email', 'title')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [ChatMessageInline]
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'User Email'
    user_email.admin_order_field = 'user__email'

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'chat_link', 'role', 'short_content', 'created_at')
    list_filter = ('role', 'created_at')
    search_fields = ('content', 'chat__user__email', 'chat__title')
    readonly_fields = ('created_at', 'formatted_content')
    
    def chat_link(self, obj):
        url = reverse('admin:ai_chat_chat_change', args=[obj.chat_id])
        return format_html('<a href="{}">{}</a>', url, f"Chat {obj.chat_id}")
    chat_link.short_description = 'Chat'
    
    def short_content(self, obj):
        return f"{obj.content[:100]}..." if len(obj.content) > 100 else obj.content
    short_content.short_description = 'Content'
    
    def formatted_content(self, obj):
        return mark_safe(f'<div style="max-height: 300px; overflow: auto; padding: 10px; background: #f5f5f5; border-radius: 5px; white-space: pre-wrap;">{obj.content}</div>')
    formatted_content.short_description = 'Full Content'
