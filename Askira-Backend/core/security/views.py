"""
Security-related views for the Askira project.

This module provides views for security-related functionality, including:
- CSP violation reporting
- Security monitoring and logging
"""

import json
import logging
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from .models import CSPViolation

# Set up logging
logger = logging.getLogger(__name__)


@csrf_exempt
@require_POST
def csp_report(request):
    """
    View for handling Content Security Policy violation reports.

    This view receives CSP violation reports from browsers and logs them
    for monitoring and analysis. It also stores the reports in the database
    for later analysis. It does not require CSRF protection or authentication
    since it needs to be accessible to browsers sending automated reports.

    Args:
        request: The HTTP request object

    Returns:
        HttpResponse: A 204 No Content response
    """
    try:
        # CSP reports are sent as JSON in the request body
        if request.content_type == 'application/csp-report':
            # Parse the CSP report from the request body
            data = json.loads(request.body.decode('utf-8'))
            csp_report = data.get('csp-report', {})

            # Log the CSP violation
            logger.warning(
                "CSP Violation: %s",
                json.dumps(csp_report, indent=2)
            )

            # Store the CSP violation in the database
            store_csp_violation(csp_report, request)

        elif request.content_type == 'application/json':
            # Some browsers might send the report with a different content type
            data = json.loads(request.body.decode('utf-8'))
            csp_report = data.get('csp-report', data)

            # Log the CSP violation
            logger.warning(
                "CSP Violation: %s",
                json.dumps(csp_report, indent=2)
            )

            # Store the CSP violation in the database
            store_csp_violation(csp_report, request)

        else:
            logger.warning(
                "CSP Violation report with unexpected content type: %s",
                request.content_type
            )
    except json.JSONDecodeError:
        logger.error(
            "Failed to parse CSP violation report: %s",
            request.body.decode('utf-8', errors='replace')
        )
    except Exception as e:
        logger.exception("Error processing CSP violation report: %s", str(e))

    # Return a 204 No Content response
    return HttpResponse(status=204)


def store_csp_violation(csp_report, request):
    """
    Store a CSP violation report in the database.

    Args:
        csp_report (dict): The CSP violation report
        request: The HTTP request object
    """
    try:
        # Extract data from the CSP report
        blocked_uri = csp_report.get('blocked-uri', '')
        violated_directive = csp_report.get('violated-directive', '')
        document_uri = csp_report.get('document-uri', '')
        referrer = csp_report.get('referrer', '')
        source_file = csp_report.get('source-file', '')
        line_number = csp_report.get('line-number', '')
        column_number = csp_report.get('column-number', '')

        # Get request information
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        ip_address = request.META.get('REMOTE_ADDR', '')

        # Create a new CSP violation record
        CSPViolation.objects.create(
            blocked_uri=blocked_uri,
            violated_directive=violated_directive,
            document_uri=document_uri,
            referrer=referrer,
            source_file=source_file,
            line_number=line_number,
            column_number=column_number,
            user_agent=user_agent,
            ip_address=ip_address,
            report=json.dumps(csp_report)
        )
    except Exception as e:
        logger.exception("Error storing CSP violation: %s", str(e))


class CSPReportView(APIView):
    """
    API view for handling Content Security Policy violation reports.

    This view provides a REST API endpoint for receiving CSP violation reports.
    It does not require authentication since it needs to be accessible to
    browsers sending automated reports.
    """
    permission_classes = [AllowAny]

    def post(self, request, format=None):
        """
        Handle POST requests with CSP violation reports.

        Args:
            request: The HTTP request object
            format: The format of the request (not used)

        Returns:
            Response: A 204 No Content response
        """
        try:
            # Extract the CSP report from the request data
            data = request.data
            csp_report = data.get('csp-report', data)

            # Log the CSP violation
            logger.warning(
                "CSP Violation: %s",
                json.dumps(csp_report, indent=2)
            )

            # Store the CSP violation in the database
            store_csp_violation(csp_report, request)

        except Exception as e:
            logger.exception("Error processing CSP violation report: %s", str(e))

        # Return a 204 No Content response
        return Response(status=status.HTTP_204_NO_CONTENT)
