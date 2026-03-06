from django.contrib import admin
from .models import Thread, Reply, Report, ForumCategory, UserWarning, UserSuspension, UserBan
from .moderation import ModerationAction

@admin.register(Thread)
class ThreadAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'created_at', 'is_pinned', 'is_locked')
    list_filter = ('category', 'is_pinned', 'is_locked')
    search_fields = ('title', 'content', 'author__username')
    actions = ['lock_threads', 'unlock_threads', 'pin_threads', 'unpin_threads']

    def lock_threads(self, request, queryset):
        queryset.update(is_locked=True)
    lock_threads.short_description = "Lock selected threads"

    def unlock_threads(self, request, queryset):
        queryset.update(is_locked=False)
    unlock_threads.short_description = "Unlock selected threads"

    def pin_threads(self, request, queryset):
        queryset.update(is_pinned=True)
    pin_threads.short_description = "Pin selected threads"

    def unpin_threads(self, request, queryset):
        queryset.update(is_pinned=False)
    unpin_threads.short_description = "Unpin selected threads"

@admin.register(Reply)
class ReplyAdmin(admin.ModelAdmin):
    list_display = ('thread', 'author', 'created_at', 'is_solution')
    list_filter = ('thread', 'is_solution')
    search_fields = ('content', 'author__username', 'thread__title')

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('reporter', 'content_type', 'reason', 'status', 'created_at')
    list_filter = ('content_type', 'reason', 'status')
    search_fields = ('details', 'reporter__username')
    actions = ['mark_as_resolved', 'mark_as_dismissed']

    def mark_as_resolved(self, request, queryset):
        queryset.update(status='resolved', reviewed_by=request.user)
    mark_as_resolved.short_description = "Mark selected reports as resolved"

    def mark_as_dismissed(self, request, queryset):
        queryset.update(status='dismissed', reviewed_by=request.user)
    mark_as_dismissed.short_description = "Mark selected reports as dismissed"

@admin.register(ForumCategory)
class ForumCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'order', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(UserWarning)
class UserWarningAdmin(admin.ModelAdmin):
    list_display = ('user', 'level', 'issued_by', 'created_at', 'acknowledged')
    list_filter = ('level', 'acknowledged')
    search_fields = ('user__username', 'reason', 'details')

@admin.register(UserSuspension)
class UserSuspensionAdmin(admin.ModelAdmin):
    list_display = ('user', 'suspended_by', 'start_date', 'end_date', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('user__username', 'reason')

@admin.register(UserBan)
class UserBanAdmin(admin.ModelAdmin):
    list_display = ('user', 'banned_by', 'start_date', 'end_date', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('user__username', 'reason')

@admin.register(ModerationAction)
class ModerationActionAdmin(admin.ModelAdmin):
    list_display = ('action_type', 'moderator', 'created_at')
    list_filter = ('action_type',)
    search_fields = ('moderator__username', 'reason', 'notes')
    readonly_fields = ('moderator', 'action_type', 'thread', 'reply', 'user', 'report', 'reason', 'notes', 'created_at')
