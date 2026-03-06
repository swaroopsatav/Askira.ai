from django.db import models
from django.conf import settings
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver

class DataProcessingConsent(models.Model):
    """
    Model to track user consent for data processing.
    This is important for GDPR compliance.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='data_processing_consents'
    )
    terms_accepted = models.BooleanField(default=False)
    privacy_accepted = models.BooleanField(default=False)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)
    consent_date = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = 'Data Processing Consent'
        verbose_name_plural = 'Data Processing Consents'
        ordering = ['-consent_date']

    def __str__(self):
        return f"{self.user.username} - Consent on {self.consent_date}"

class ContentModerationAction(models.Model):
    """
    Model to track content moderation actions.
    This is important for compliance and audit purposes.
    """
    CONTENT_TYPES = [
        ('chat_message', 'Chat Message'),
        ('forum_thread', 'Forum Thread'),
        ('forum_reply', 'Forum Reply'),
        ('user_profile', 'User Profile'),
        ('other', 'Other'),
    ]

    ACTION_TYPES = [
        ('flag', 'Flag for Review'),
        ('hide', 'Hide Content'),
        ('redact', 'Redact PII'),
        ('block', 'Block Content'),
        ('approve', 'Approve Content'),
        ('other', 'Other'),
    ]

    REASON_TYPES = [
        ('inappropriate', 'Inappropriate Content'),
        ('pii', 'Contains PII'),
        ('prompt_injection', 'Prompt Injection Attempt'),
        ('harmful_request', 'Harmful Request'),
        ('student_harmful', 'Student-Specific Harmful Content'),
        ('spam', 'Spam'),
        ('other', 'Other'),
    ]

    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES)
    content_id = models.CharField(max_length=100)  # ID of the moderated content
    action_type = models.CharField(max_length=20, choices=ACTION_TYPES)
    reason = models.CharField(max_length=20, choices=REASON_TYPES)
    details = models.TextField(blank=True, null=True)
    score = models.IntegerField(null=True, blank=True)  # Safety/appropriateness score
    issues = models.TextField(blank=True, null=True)  # Detected issues
    original_content = models.TextField(blank=True, null=True)  # Original content before moderation
    modified_content = models.TextField(blank=True, null=True)  # Content after moderation
    performed_by = models.CharField(max_length=20, default='system')  # 'system' or 'human'
    moderator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='content_moderation_actions'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='moderated_content'
    )
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = 'Content Moderation Action'
        verbose_name_plural = 'Content Moderation Actions'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['content_type', 'content_id']),
            models.Index(fields=['user']),
            models.Index(fields=['action_type']),
            models.Index(fields=['reason']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.get_action_type_display()} - {self.content_type}:{self.content_id} - {self.created_at}"

class DataDeletionRequest(models.Model):
    """
    Model to track user requests for data deletion.
    This is important for GDPR's "right to be forgotten".
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('rejected', 'Rejected'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='data_deletion_requests'
    )
    email = models.EmailField()  # Store email separately in case user is deleted
    request_date = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    completion_date = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name = 'Data Deletion Request'
        verbose_name_plural = 'Data Deletion Requests'
        ordering = ['-request_date']

    def __str__(self):
        return f"Deletion Request - {self.email} - {self.status}"

class DataExportRequest(models.Model):
    """
    Model to track user requests for data export.
    This is important for GDPR's "right to data portability".
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    FORMAT_CHOICES = [
        ('json', 'JSON'),
        ('csv', 'CSV'),
        ('xml', 'XML'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='data_export_requests'
    )
    request_date = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    format = models.CharField(max_length=10, choices=FORMAT_CHOICES, default='json')
    completion_date = models.DateTimeField(null=True, blank=True)
    download_url = models.URLField(null=True, blank=True)
    expiry_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Data Export Request'
        verbose_name_plural = 'Data Export Requests'
        ordering = ['-request_date']

    def __str__(self):
        return f"Export Request - {self.user.username} - {self.status}"


class StudentDataProtectionCompliance(models.Model):
    """
    Model to track compliance with student data protection guidelines.
    This is important for educational data protection regulations like FERPA, GDPR, etc.
    """
    SENSITIVITY_LEVELS = [
        ('high', 'High Sensitivity'),
        ('medium', 'Medium Sensitivity'),
        ('low', 'Low Sensitivity'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='data_protection_compliance'
    )
    data_minimization_verified = models.BooleanField(
        default=False,
        help_text="Verified that only necessary student data is collected"
    )
    purpose_limitation_verified = models.BooleanField(
        default=False,
        help_text="Verified that student data is used only for intended purposes"
    )
    storage_limitation_verified = models.BooleanField(
        default=False,
        help_text="Verified that student data retention policies are enforced"
    )
    security_measures_verified = models.BooleanField(
        default=False,
        help_text="Verified that appropriate security measures are in place"
    )
    transparency_verified = models.BooleanField(
        default=False,
        help_text="Verified that student is informed about data usage"
    )
    access_rights_verified = models.BooleanField(
        default=False,
        help_text="Verified that student can access and correct their data"
    )
    consent_verified = models.BooleanField(
        default=False,
        help_text="Verified that appropriate consent has been obtained"
    )
    data_sensitivity_level = models.CharField(
        max_length=10,
        choices=SENSITIVITY_LEVELS,
        default='medium',
        help_text="The sensitivity level of the student's data"
    )
    last_compliance_check = models.DateTimeField(
        default=timezone.now,
        help_text="When compliance was last verified"
    )
    next_compliance_check = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the next compliance check is scheduled"
    )
    compliance_notes = models.TextField(
        blank=True,
        null=True,
        help_text="Notes about compliance status or issues"
    )

    class Meta:
        verbose_name = 'Student Data Protection Compliance'
        verbose_name_plural = 'Student Data Protection Compliance Records'
        ordering = ['-last_compliance_check']

    def __str__(self):
        return f"Data Protection Compliance - {self.user.username}"

    def is_fully_compliant(self):
        """Check if all compliance requirements are met"""
        return (
            self.data_minimization_verified and
            self.purpose_limitation_verified and
            self.storage_limitation_verified and
            self.security_measures_verified and
            self.transparency_verified and
            self.access_rights_verified and
            self.consent_verified
        )

    def calculate_compliance_percentage(self):
        """Calculate the percentage of compliance requirements met"""
        fields = [
            self.data_minimization_verified,
            self.purpose_limitation_verified,
            self.storage_limitation_verified,
            self.security_measures_verified,
            self.transparency_verified,
            self.access_rights_verified,
            self.consent_verified
        ]

        true_count = sum(1 for field in fields if field)
        return (true_count / len(fields)) * 100


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_or_update_student_compliance(sender, instance, **kwargs):
    """
    Signal handler to create or update StudentDataProtectionCompliance when a user is saved.
    Creates a compliance record if the user is a student and doesn't have one.
    """
    # Import User model here to avoid circular import
    from users.models import User

    # Check if the user is a student
    if instance.role == User.STUDENT:
        # Create or get the compliance record
        StudentDataProtectionCompliance.objects.get_or_create(user=instance)
    else:
        # If user is not a student but has a compliance record, delete it
        StudentDataProtectionCompliance.objects.filter(user=instance).delete()
