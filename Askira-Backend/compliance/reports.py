"""
Compliance reporting functionality.
This module provides functions to generate compliance reports.
"""

import logging
import csv
import json
from io import StringIO
from datetime import timedelta
from django.utils import timezone
from django.db.models import Count, Q
from django.http import HttpResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from users.permissions import IsAdmin
from users.utils import api_response
from .models import DataProcessingConsent, DataDeletionRequest, DataExportRequest
from .audit import log_compliance_report_generate

logger = logging.getLogger(__name__)

def generate_consent_report(start_date=None, end_date=None, format='json'):
    """
    Generate a report of user consents.
    
    Args:
        start_date: The start date for the report
        end_date: The end date for the report
        format: The format of the report (json or csv)
        
    Returns:
        The report data in the specified format
    """
    if not start_date:
        start_date = timezone.now() - timedelta(days=30)
    if not end_date:
        end_date = timezone.now()
        
    consents = DataProcessingConsent.objects.filter(
        consent_date__gte=start_date,
        consent_date__lte=end_date
    )
    
    # Get consent statistics
    total_consents = consents.count()
    terms_accepted = consents.filter(terms_accepted=True).count()
    privacy_accepted = consents.filter(privacy_accepted=True).count()
    both_accepted = consents.filter(terms_accepted=True, privacy_accepted=True).count()
    
    # Get daily consent counts
    daily_consents = consents.extra({'date': "date(consent_date)"}).values('date').annotate(count=Count('id'))
    
    report_data = {
        'report_type': 'consent_report',
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat(),
        'total_consents': total_consents,
        'terms_accepted': terms_accepted,
        'privacy_accepted': privacy_accepted,
        'both_accepted': both_accepted,
        'daily_consents': list(daily_consents)
    }
    
    if format == 'json':
        return report_data
    elif format == 'csv':
        output = StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(['Report Type', 'Start Date', 'End Date', 'Total Consents', 
                         'Terms Accepted', 'Privacy Accepted', 'Both Accepted'])
        
        # Write summary row
        writer.writerow(['Consent Report', start_date.isoformat(), end_date.isoformat(),
                         total_consents, terms_accepted, privacy_accepted, both_accepted])
        
        # Write daily data
        writer.writerow([])
        writer.writerow(['Date', 'Consent Count'])
        for day in daily_consents:
            writer.writerow([day['date'], day['count']])
            
        return output.getvalue()
    else:
        raise ValueError(f"Unsupported format: {format}")

def generate_deletion_report(start_date=None, end_date=None, format='json'):
    """
    Generate a report of data deletion requests.
    
    Args:
        start_date: The start date for the report
        end_date: The end date for the report
        format: The format of the report (json or csv)
        
    Returns:
        The report data in the specified format
    """
    if not start_date:
        start_date = timezone.now() - timedelta(days=30)
    if not end_date:
        end_date = timezone.now()
        
    deletion_requests = DataDeletionRequest.objects.filter(
        request_date__gte=start_date,
        request_date__lte=end_date
    )
    
    # Get deletion request statistics
    total_requests = deletion_requests.count()
    pending_requests = deletion_requests.filter(status='pending').count()
    processing_requests = deletion_requests.filter(status='processing').count()
    completed_requests = deletion_requests.filter(status='completed').count()
    rejected_requests = deletion_requests.filter(status='rejected').count()
    
    # Get average completion time for completed requests
    avg_completion_time = None
    completed_with_dates = deletion_requests.filter(
        status='completed',
        completion_date__isnull=False
    )
    if completed_with_dates.exists():
        total_time = timedelta()
        count = 0
        for request in completed_with_dates:
            if request.completion_date and request.request_date:
                total_time += request.completion_date - request.request_date
                count += 1
        if count > 0:
            avg_completion_time = (total_time / count).total_seconds() / 86400  # Convert to days
    
    # Get daily request counts
    daily_requests = deletion_requests.extra({'date': "date(request_date)"}).values('date').annotate(count=Count('id'))
    
    report_data = {
        'report_type': 'deletion_report',
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat(),
        'total_requests': total_requests,
        'pending_requests': pending_requests,
        'processing_requests': processing_requests,
        'completed_requests': completed_requests,
        'rejected_requests': rejected_requests,
        'avg_completion_time_days': avg_completion_time,
        'daily_requests': list(daily_requests)
    }
    
    if format == 'json':
        return report_data
    elif format == 'csv':
        output = StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(['Report Type', 'Start Date', 'End Date', 'Total Requests', 
                         'Pending', 'Processing', 'Completed', 'Rejected', 'Avg Completion Time (days)'])
        
        # Write summary row
        writer.writerow(['Deletion Report', start_date.isoformat(), end_date.isoformat(),
                         total_requests, pending_requests, processing_requests, 
                         completed_requests, rejected_requests, avg_completion_time])
        
        # Write daily data
        writer.writerow([])
        writer.writerow(['Date', 'Request Count'])
        for day in daily_requests:
            writer.writerow([day['date'], day['count']])
            
        return output.getvalue()
    else:
        raise ValueError(f"Unsupported format: {format}")

def generate_export_report(start_date=None, end_date=None, format='json'):
    """
    Generate a report of data export requests.
    
    Args:
        start_date: The start date for the report
        end_date: The end date for the report
        format: The format of the report (json or csv)
        
    Returns:
        The report data in the specified format
    """
    if not start_date:
        start_date = timezone.now() - timedelta(days=30)
    if not end_date:
        end_date = timezone.now()
        
    export_requests = DataExportRequest.objects.filter(
        request_date__gte=start_date,
        request_date__lte=end_date
    )
    
    # Get export request statistics
    total_requests = export_requests.count()
    pending_requests = export_requests.filter(status='pending').count()
    processing_requests = export_requests.filter(status='processing').count()
    completed_requests = export_requests.filter(status='completed').count()
    failed_requests = export_requests.filter(status='failed').count()
    
    # Get format statistics
    json_requests = export_requests.filter(format='json').count()
    csv_requests = export_requests.filter(format='csv').count()
    xml_requests = export_requests.filter(format='xml').count()
    
    # Get average completion time for completed requests
    avg_completion_time = None
    completed_with_dates = export_requests.filter(
        status='completed',
        completion_date__isnull=False
    )
    if completed_with_dates.exists():
        total_time = timedelta()
        count = 0
        for request in completed_with_dates:
            if request.completion_date and request.request_date:
                total_time += request.completion_date - request.request_date
                count += 1
        if count > 0:
            avg_completion_time = (total_time / count).total_seconds() / 86400  # Convert to days
    
    # Get daily request counts
    daily_requests = export_requests.extra({'date': "date(request_date)"}).values('date').annotate(count=Count('id'))
    
    report_data = {
        'report_type': 'export_report',
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat(),
        'total_requests': total_requests,
        'pending_requests': pending_requests,
        'processing_requests': processing_requests,
        'completed_requests': completed_requests,
        'failed_requests': failed_requests,
        'json_requests': json_requests,
        'csv_requests': csv_requests,
        'xml_requests': xml_requests,
        'avg_completion_time_days': avg_completion_time,
        'daily_requests': list(daily_requests)
    }
    
    if format == 'json':
        return report_data
    elif format == 'csv':
        output = StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(['Report Type', 'Start Date', 'End Date', 'Total Requests', 
                         'Pending', 'Processing', 'Completed', 'Failed', 
                         'JSON Format', 'CSV Format', 'XML Format',
                         'Avg Completion Time (days)'])
        
        # Write summary row
        writer.writerow(['Export Report', start_date.isoformat(), end_date.isoformat(),
                         total_requests, pending_requests, processing_requests, 
                         completed_requests, failed_requests,
                         json_requests, csv_requests, xml_requests,
                         avg_completion_time])
        
        # Write daily data
        writer.writerow([])
        writer.writerow(['Date', 'Request Count'])
        for day in daily_requests:
            writer.writerow([day['date'], day['count']])
            
        return output.getvalue()
    else:
        raise ValueError(f"Unsupported format: {format}")

def generate_audit_log_report(start_date=None, end_date=None, activity_types=None, format='json'):
    """
    Generate a report of compliance-related audit logs.
    
    Args:
        start_date: The start date for the report
        end_date: The end date for the report
        activity_types: List of activity types to include (defaults to all compliance types)
        format: The format of the report (json or csv)
        
    Returns:
        The report data in the specified format
    """
    if not start_date:
        start_date = timezone.now() - timedelta(days=30)
    if not end_date:
        end_date = timezone.now()
        
    # Default to all compliance-related activity types
    if not activity_types:
        activity_types = [
            UserActivity.CONSENT_RECORD,
            UserActivity.CONSENT_UPDATE,
            UserActivity.DATA_DELETION_REQUEST,
            UserActivity.DATA_DELETION_PROCESS,
            UserActivity.DATA_DELETION_COMPLETE,
            UserActivity.DATA_EXPORT_REQUEST,
            UserActivity.DATA_EXPORT_PROCESS,
            UserActivity.DATA_EXPORT_COMPLETE,
            UserActivity.COMPLIANCE_REPORT_GENERATE,
            UserActivity.COMPLIANCE_SETTINGS_UPDATE
        ]
        
    activities = UserActivity.objects.filter(
        timestamp__gte=start_date,
        timestamp__lte=end_date,
        activity_type__in=activity_types
    )
    
    # Get activity statistics
    total_activities = activities.count()
    activities_by_type = activities.values('activity_type').annotate(count=Count('activity_type'))
    
    # Get daily activity counts
    daily_activities = activities.extra({'date': "date(timestamp)"}).values('date').annotate(count=Count('id'))
    
    # Get activities by user (top 10 users)
    activities_by_user = activities.values('user__username').annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    
    report_data = {
        'report_type': 'audit_log_report',
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat(),
        'total_activities': total_activities,
        'activities_by_type': list(activities_by_type),
        'activities_by_user': list(activities_by_user),
        'daily_activities': list(daily_activities)
    }
    
    if format == 'json':
        return report_data
    elif format == 'csv':
        output = StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(['Report Type', 'Start Date', 'End Date', 'Total Activities'])
        
        # Write summary row
        writer.writerow(['Audit Log Report', start_date.isoformat(), end_date.isoformat(), total_activities])
        
        # Write activities by type
        writer.writerow([])
        writer.writerow(['Activity Type', 'Count'])
        for activity in activities_by_type:
            writer.writerow([activity['activity_type'], activity['count']])
        
        # Write activities by user
        writer.writerow([])
        writer.writerow(['Username', 'Activity Count'])
        for user_activity in activities_by_user:
            writer.writerow([user_activity['user__username'], user_activity['count']])
        
        # Write daily data
        writer.writerow([])
        writer.writerow(['Date', 'Activity Count'])
        for day in daily_activities:
            writer.writerow([day['date'], day['count']])
            
        return output.getvalue()
    else:
        raise ValueError(f"Unsupported format: {format}")

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def generate_report(request):
    """
    Generate a compliance report.
    
    This endpoint allows admins to generate various compliance reports.
    
    Parameters:
        request (Request): The request object
        
    Query Parameters:
        report_type (str): The type of report to generate (consent, deletion, export, audit_log)
        start_date (str, optional): The start date for the report (ISO format)
        end_date (str, optional): The end date for the report (ISO format)
        format (str, optional): The format of the report (json or csv)
        
    Returns:
        Response: The generated report
    """
    report_type = request.query_params.get('report_type')
    format = request.query_params.get('format', 'json')
    
    if format not in ['json', 'csv']:
        return api_response(
            errors={"format": ["Invalid format. Must be 'json' or 'csv'."]},
            message="Invalid format",
            success=False,
            status_code=400,
            request=request
        )
    
    # Parse dates if provided
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    
    if start_date:
        try:
            start_date = timezone.datetime.fromisoformat(start_date)
        except ValueError:
            return api_response(
                errors={"start_date": ["Invalid date format. Use ISO format (YYYY-MM-DD)."]},
                message="Invalid date format",
                success=False,
                status_code=400,
                request=request
            )
    
    if end_date:
        try:
            end_date = timezone.datetime.fromisoformat(end_date)
        except ValueError:
            return api_response(
                errors={"end_date": ["Invalid date format. Use ISO format (YYYY-MM-DD)."]},
                message="Invalid date format",
                success=False,
                status_code=400,
                request=request
            )
    
    try:
        if report_type == 'consent':
            report_data = generate_consent_report(start_date, end_date, format)
        elif report_type == 'deletion':
            report_data = generate_deletion_report(start_date, end_date, format)
        elif report_type == 'export':
            report_data = generate_export_report(start_date, end_date, format)
        elif report_type == 'audit_log':
            activity_types = request.query_params.getlist('activity_type')
            report_data = generate_audit_log_report(start_date, end_date, activity_types, format)
        else:
            return api_response(
                errors={"report_type": ["Invalid report type."]},
                message="Invalid report type",
                success=False,
                status_code=400,
                request=request
            )
        
        # Log the report generation
        log_compliance_report_generate(
            user=request.user,
            report_type=report_type,
            report_params={
                'start_date': start_date.isoformat() if start_date else None,
                'end_date': end_date.isoformat() if end_date else None,
                'format': format,
                'activity_types': request.query_params.getlist('activity_type') if report_type == 'audit_log' else None
            }
        )
        
        if format == 'json':
            return api_response(
                data=report_data,
                message=f"{report_type.capitalize()} report generated successfully",
                success=True,
                request=request
            )
        elif format == 'csv':
            response = HttpResponse(content_type='text/csv')
            response['Content-Disposition'] = f'attachment; filename="{report_type}_report.csv"'
            response.write(report_data)
            return response
            
    except Exception as e:
        logger.error(f"Error generating report: {str(e)}")
        return api_response(
            errors={"detail": [str(e)]},
            message="Error generating report",
            success=False,
            status_code=500,
            request=request
        )