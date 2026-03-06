"""
Utility functions for compliance audit logging.
This module provides functions to log compliance-related activities using the activity_log module.
"""

import logging
from django.utils import timezone

logger = logging.getLogger(__name__)

def log_compliance_activity(user, activity_type, description=None, data=None, ip_address=None, user_agent=None):
    """
    Log a compliance-related activity.
    
    Args:
        user: The user performing the activity
        activity_type: The type of activity (from UserActivity model)
        description: A description of the activity
        data: Additional data related to the activity (will be stored as JSON)
        ip_address: The IP address of the user
        user_agent: The user agent of the user's browser
        
    Returns:
        The created UserActivity instance
    """
    try:
        activity = UserActivity.objects.create(
            user=user,
            activity_type=activity_type,
            description=description,
            data=data,
            ip_address=ip_address,
            user_agent=user_agent,
            timestamp=timezone.now()
        )
        logger.info(f"Compliance activity logged: {activity_type} by {user.username if user else 'Anonymous'}")
        return activity
    except Exception as e:
        logger.error(f"Error logging compliance activity: {str(e)}")
        return None

def log_consent_record(user, consent_data, ip_address=None, user_agent=None):
    """
    Log a consent record activity.
    
    Args:
        user: The user giving consent
        consent_data: Data about the consent (terms accepted, privacy accepted, etc.)
        ip_address: The IP address of the user
        user_agent: The user agent of the user's browser
    """
    return log_compliance_activity(
        user=user,
        activity_type=UserActivity.CONSENT_RECORD,
        description=f"User {user.username} recorded consent",
        data=consent_data,
        ip_address=ip_address,
        user_agent=user_agent
    )

def log_consent_update(user, consent_data, ip_address=None, user_agent=None):
    """
    Log a consent update activity.
    
    Args:
        user: The user updating consent
        consent_data: Data about the updated consent
        ip_address: The IP address of the user
        user_agent: The user agent of the user's browser
    """
    return log_compliance_activity(
        user=user,
        activity_type=UserActivity.CONSENT_UPDATE,
        description=f"User {user.username} updated consent",
        data=consent_data,
        ip_address=ip_address,
        user_agent=user_agent
    )

def log_data_deletion_request(user, request_data, ip_address=None, user_agent=None):
    """
    Log a data deletion request activity.
    
    Args:
        user: The user requesting data deletion
        request_data: Data about the deletion request
        ip_address: The IP address of the user
        user_agent: The user agent of the user's browser
    """
    return log_compliance_activity(
        user=user,
        activity_type=UserActivity.DATA_DELETION_REQUEST,
        description=f"User {user.username} requested data deletion",
        data=request_data,
        ip_address=ip_address,
        user_agent=user_agent
    )

def log_data_deletion_process(user, request_id, admin_user, notes=None):
    """
    Log a data deletion process activity.
    
    Args:
        user: The user whose data is being deleted
        request_id: The ID of the deletion request
        admin_user: The admin processing the request
        notes: Any notes about the processing
    """
    return log_compliance_activity(
        user=admin_user,
        activity_type=UserActivity.DATA_DELETION_PROCESS,
        description=f"Admin {admin_user.username} processed data deletion request for {user.username}",
        data={
            'request_id': request_id,
            'user_id': user.id,
            'user_email': user.email,
            'notes': notes
        }
    )

def log_data_deletion_complete(user, request_id, admin_user, notes=None):
    """
    Log a data deletion completion activity.
    
    Args:
        user: The user whose data was deleted
        request_id: The ID of the deletion request
        admin_user: The admin who completed the deletion
        notes: Any notes about the completion
    """
    return log_compliance_activity(
        user=admin_user,
        activity_type=UserActivity.DATA_DELETION_COMPLETE,
        description=f"Admin {admin_user.username} completed data deletion for {user.email}",
        data={
            'request_id': request_id,
            'user_email': user.email,
            'notes': notes
        }
    )

def log_data_export_request(user, request_data, ip_address=None, user_agent=None):
    """
    Log a data export request activity.
    
    Args:
        user: The user requesting data export
        request_data: Data about the export request
        ip_address: The IP address of the user
        user_agent: The user agent of the user's browser
    """
    return log_compliance_activity(
        user=user,
        activity_type=UserActivity.DATA_EXPORT_REQUEST,
        description=f"User {user.username} requested data export",
        data=request_data,
        ip_address=ip_address,
        user_agent=user_agent
    )

def log_data_export_process(user, request_id, admin_user=None, notes=None):
    """
    Log a data export process activity.
    
    Args:
        user: The user whose data is being exported
        request_id: The ID of the export request
        admin_user: The admin processing the request (if applicable)
        notes: Any notes about the processing
    """
    actor = admin_user if admin_user else user
    description = (
        f"Admin {admin_user.username} processed data export request for {user.username}"
        if admin_user else
        f"System processed data export request for {user.username}"
    )
    
    return log_compliance_activity(
        user=actor,
        activity_type=UserActivity.DATA_EXPORT_PROCESS,
        description=description,
        data={
            'request_id': request_id,
            'user_id': user.id,
            'user_email': user.email,
            'notes': notes
        }
    )

def log_data_export_complete(user, request_id, admin_user=None, notes=None):
    """
    Log a data export completion activity.
    
    Args:
        user: The user whose data was exported
        request_id: The ID of the export request
        admin_user: The admin who completed the export (if applicable)
        notes: Any notes about the completion
    """
    actor = admin_user if admin_user else user
    description = (
        f"Admin {admin_user.username} completed data export for {user.username}"
        if admin_user else
        f"System completed data export for {user.username}"
    )
    
    return log_compliance_activity(
        user=actor,
        activity_type=UserActivity.DATA_EXPORT_COMPLETE,
        description=description,
        data={
            'request_id': request_id,
            'user_id': user.id,
            'user_email': user.email,
            'notes': notes
        }
    )

def log_compliance_report_generate(user, report_type, report_params=None):
    """
    Log a compliance report generation activity.
    
    Args:
        user: The user generating the report
        report_type: The type of compliance report
        report_params: Parameters used for the report
    """
    return log_compliance_activity(
        user=user,
        activity_type=UserActivity.COMPLIANCE_REPORT_GENERATE,
        description=f"User {user.username} generated {report_type} compliance report",
        data={
            'report_type': report_type,
            'report_params': report_params
        }
    )

def log_compliance_settings_update(user, settings_data):
    """
    Log a compliance settings update activity.
    
    Args:
        user: The user updating the settings
        settings_data: Data about the updated settings
    """
    return log_compliance_activity(
        user=user,
        activity_type=UserActivity.COMPLIANCE_SETTINGS_UPDATE,
        description=f"User {user.username} updated compliance settings",
        data=settings_data
    )