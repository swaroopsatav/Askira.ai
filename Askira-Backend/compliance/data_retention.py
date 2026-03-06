"""
Data retention policies for the Askira project.

This module defines data retention periods for different types of data
and provides utilities to enforce these policies in compliance with GDPR.
"""

from django.db import models
from django.utils import timezone
from django.conf import settings
import logging
from datetime import timedelta
from typing import Dict, List, Any, Optional, Type

logger = logging.getLogger(__name__)

# Define retention periods for different types of data (in days)
RETENTION_PERIODS = {
    # User data
    'user_activity_logs': 365,  # Keep activity logs for 1 year
    'user_login_history': 90,   # Keep login history for 90 days
    'user_session_data': 30,    # Keep session data for 30 days

    # Payment data
    'payment_records': 730,     # Keep payment records for 2 years (financial regulations)
    'payment_methods': 30,      # Keep payment methods for 30 days after account deletion

    # Communication data
    'chat_messages': 180,       # Keep chat messages for 6 months
    'email_logs': 90,           # Keep email logs for 90 days

    # Consent records
    'consent_records': 730,     # Keep consent records for 2 years after last activity

    # Export data
    'data_exports': 30,         # Keep data exports for 30 days

    # Deletion requests
    'deletion_requests': 365,   # Keep deletion request records for 1 year (for audit purposes)

    # Student data (subject to educational data protection regulations)
    'study_sessions': 365,      # Keep study session data for 1 year
    'study_challenges': 365,    # Keep study challenge data for 1 year
    'study_reports': 365,       # Keep study reports for 1 year
    'student_notes': 180,       # Keep student notes for 6 months
    'student_progress': 730,    # Keep student progress data for 2 years (for academic continuity)
    'inactive_student_data': 90,# Keep inactive student data for 90 days after account inactivity
}

# Define PII data classification
PII_CLASSIFICATION = {
    'high_sensitivity': [
        'social_security_number',
        'credit_card_number',
        'bank_account_number',
        'password',
        'biometric_data',
        'student_id',
        'academic_record',
        'disability_information',
        'counseling_records',
    ],
    'medium_sensitivity': [
        'full_name',
        'email',
        'phone_number',
        'date_of_birth',
        'address',
        'study_habits',
        'learning_progress',
        'assessment_scores',
        'course_enrollment',
        'study_notes',
    ],
    'low_sensitivity': [
        'username',
        'preferences',
        'subscription_status',
        'ip_address',
        'study_duration',
        'topic_interests',
        'challenge_participation',
    ]
}

class DataRetentionManager:
    """
    Manager class for enforcing data retention policies.
    """

    @staticmethod
    def apply_retention_policy(model_class: Type[models.Model], 
                               date_field: str, 
                               retention_type: str,
                               additional_filters: Optional[Dict] = None) -> int:
        """
        Apply retention policy to a model by deleting records older than the retention period.

        Args:
            model_class: The Django model class to apply the policy to
            date_field: The name of the date field to check against
            retention_type: The type of data (key in RETENTION_PERIODS)
            additional_filters: Additional filters to apply to the queryset

        Returns:
            int: Number of records deleted
        """
        if retention_type not in RETENTION_PERIODS:
            logger.error(f"Unknown retention type: {retention_type}")
            return 0

        retention_days = RETENTION_PERIODS[retention_type]
        cutoff_date = timezone.now() - timedelta(days=retention_days)

        filters = {f"{date_field}__lt": cutoff_date}
        if additional_filters:
            filters.update(additional_filters)

        # Get count before deletion for logging
        count = model_class.objects.filter(**filters).count()

        # Delete the records
        model_class.objects.filter(**filters).delete()

        logger.info(f"Deleted {count} {model_class.__name__} records older than {retention_days} days")
        return count

    @staticmethod
    def anonymize_data(model_class: Type[models.Model], 
                       fields_to_anonymize: Dict[str, Any],
                       date_field: str,
                       retention_type: str,
                       additional_filters: Optional[Dict] = None) -> int:
        """
        Anonymize sensitive data in records older than the retention period.

        Args:
            model_class: The Django model class to apply the policy to
            fields_to_anonymize: Dict mapping field names to anonymized values
            date_field: The name of the date field to check against
            retention_type: The type of data (key in RETENTION_PERIODS)
            additional_filters: Additional filters to apply to the queryset

        Returns:
            int: Number of records anonymized
        """
        if retention_type not in RETENTION_PERIODS:
            logger.error(f"Unknown retention type: {retention_type}")
            return 0

        retention_days = RETENTION_PERIODS[retention_type]
        cutoff_date = timezone.now() - timedelta(days=retention_days)

        filters = {f"{date_field}__lt": cutoff_date}
        if additional_filters:
            filters.update(additional_filters)

        # Get records to anonymize
        records = model_class.objects.filter(**filters)
        count = records.count()

        # Anonymize the records
        for record in records:
            for field, anon_value in fields_to_anonymize.items():
                setattr(record, field, anon_value)
            record.save(update_fields=list(fields_to_anonymize.keys()))

        logger.info(f"Anonymized {count} {model_class.__name__} records older than {retention_days} days")
        return count

def get_pii_fields_by_sensitivity(sensitivity_level: str) -> List[str]:
    """
    Get a list of PII fields by sensitivity level.

    Args:
        sensitivity_level: The sensitivity level ('high_sensitivity', 'medium_sensitivity', 'low_sensitivity')

    Returns:
        List[str]: List of field names at the specified sensitivity level
    """
    return PII_CLASSIFICATION.get(sensitivity_level, [])

def is_pii_field(field_name: str) -> bool:
    """
    Check if a field is classified as PII.

    Args:
        field_name: The name of the field to check

    Returns:
        bool: True if the field is PII, False otherwise
    """
    for level in PII_CLASSIFICATION.values():
        if field_name in level:
            return True
    return False

def get_pii_sensitivity(field_name: str) -> Optional[str]:
    """
    Get the sensitivity level of a PII field.

    Args:
        field_name: The name of the field to check

    Returns:
        Optional[str]: The sensitivity level, or None if not PII
    """
    for level, fields in PII_CLASSIFICATION.items():
        if field_name in fields:
            return level
    return None
