from django.contrib import admin
from .models import ContentModerationAction, DataProcessingConsent, DataDeletionRequest, DataExportRequest, StudentDataProtectionCompliance

# Register your models here.

@admin.register(ContentModerationAction)
class ContentModerationActionAdmin(admin.ModelAdmin):
    list_display = ('content_type', 'content_id', 'action_type', 'reason', 'score', 'performed_by', 'created_at')
    list_filter = ('content_type', 'action_type', 'reason', 'performed_by')
    search_fields = ('content_id', 'details', 'issues', 'original_content')
    readonly_fields = ('created_at',)
    fieldsets = (
        ('Content Information', {
            'fields': ('content_type', 'content_id', 'user')
        }),
        ('Action Information', {
            'fields': ('action_type', 'reason', 'details', 'performed_by', 'moderator', 'created_at')
        }),
        ('Content Analysis', {
            'fields': ('score', 'issues')
        }),
        ('Content Data', {
            'fields': ('original_content', 'modified_content'),
            'classes': ('collapse',)
        }),
    )

@admin.register(DataProcessingConsent)
class DataProcessingConsentAdmin(admin.ModelAdmin):
    list_display = ('user', 'terms_accepted', 'privacy_accepted', 'consent_date')
    list_filter = ('terms_accepted', 'privacy_accepted')
    search_fields = ('user__username', 'ip_address')
    readonly_fields = ('consent_date',)

@admin.register(DataDeletionRequest)
class DataDeletionRequestAdmin(admin.ModelAdmin):
    list_display = ('email', 'status', 'request_date', 'completion_date')
    list_filter = ('status',)
    search_fields = ('email', 'notes')
    readonly_fields = ('request_date',)

@admin.register(DataExportRequest)
class DataExportRequestAdmin(admin.ModelAdmin):
    list_display = ('user', 'format', 'status', 'request_date', 'completion_date')
    list_filter = ('status', 'format')
    search_fields = ('user__username',)
    readonly_fields = ('request_date',)

@admin.register(StudentDataProtectionCompliance)
class StudentDataProtectionComplianceAdmin(admin.ModelAdmin):
    list_display = ('user', 'data_sensitivity_level', 'last_compliance_check', 'is_fully_compliant', 'calculate_compliance_percentage')
    list_filter = ('data_sensitivity_level', 'data_minimization_verified', 'purpose_limitation_verified', 
                  'storage_limitation_verified', 'security_measures_verified', 'transparency_verified', 
                  'access_rights_verified', 'consent_verified')
    search_fields = ('user__username', 'compliance_notes')
    readonly_fields = ('last_compliance_check',)
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'data_sensitivity_level')
        }),
        ('Compliance Status', {
            'fields': ('data_minimization_verified', 'purpose_limitation_verified', 'storage_limitation_verified',
                      'security_measures_verified', 'transparency_verified', 'access_rights_verified', 'consent_verified')
        }),
        ('Compliance Tracking', {
            'fields': ('last_compliance_check', 'next_compliance_check', 'compliance_notes')
        }),
    )
