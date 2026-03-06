import logging
import json
import csv
import os
from datetime import timedelta
from django.utils import timezone
from django.http import HttpResponse, JsonResponse
from django.conf import settings
from django.db.models import Q
from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import DataProcessingConsent, DataDeletionRequest, DataExportRequest
from .serializers import (
    DataProcessingConsentSerializer,
    DataDeletionRequestSerializer,
    DataExportRequestSerializer
)
from users.permissions import IsAdmin, IsVerifiedUser, IsActiveUser
from users.utils import api_response, encrypt, decrypt

# Set up logging
logger = logging.getLogger(__name__)

class DataProcessingConsentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing data processing consents.

    Allows users to record their consent for data processing.
    """
    serializer_class = DataProcessingConsentSerializer
    permission_classes = [permissions.IsAuthenticated, IsVerifiedUser, IsActiveUser]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['user', 'terms_accepted', 'privacy_accepted', 'consent_date']
    ordering_fields = ['consent_date']
    ordering = ['-consent_date']  # Default ordering

    def get_queryset(self):
        """
        Return consents based on user role:
        - Admins can see all consents
        - Regular users can only see their own consents
        """
        user = self.request.user
        if user.is_admin():
            return DataProcessingConsent.objects.all()
        return DataProcessingConsent.objects.filter(user=user)

    def perform_create(self, serializer):
        """
        Create a new consent record.
        If no user is provided, use the current authenticated user.
        """
        user = serializer.validated_data.get('user', self.request.user)
        serializer.save(user=user)

    @action(detail=False, methods=['post'])
    def record_consent(self, request):
        """
        Record a new consent for the current user.

        This endpoint allows recording consent with the current user.

        Parameters:
            request (Request): The request object

        Request Body:
            terms_accepted (bool): Whether the user accepted the terms
            privacy_accepted (bool): Whether the user accepted the privacy policy

        Returns:
            Response: A JSON response containing the created consent data
        """
        data = request.data.copy()
        data['user'] = request.user.id

        serializer = self.get_serializer(data=data)
        if serializer.is_valid():
            consent = serializer.save(user=request.user)

            # Log the consent record
            log_consent_record(
                user=request.user,
                consent_data={
                    'consent_id': consent.id,
                    'terms_accepted': consent.terms_accepted,
                    'privacy_accepted': consent.privacy_accepted,
                },
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT')
            )

            return api_response(
                data=serializer.data,
                message="Consent recorded successfully",
                success=True,
                request=request
            )
        return api_response(
            data=serializer.errors,
            message="Failed to record consent",
            success=False,
            status_code=status.HTTP_400_BAD_REQUEST,
            request=request
        )

    @action(detail=False, methods=['get'])
    def my_consents(self, request):
        """
        Get the current user's consents.

        This endpoint returns all consents for the current authenticated user.

        Parameters:
            request (Request): The request object

        Returns:
            Response: A JSON response containing the user's consents
        """
        queryset = DataProcessingConsent.objects.filter(user=request.user).order_by('-consent_date')
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return api_response(
            data=serializer.data,
            message="User consents retrieved successfully",
            success=True,
            request=request
        )

class DataDeletionRequestViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing data deletion requests.

    Allows users to request deletion of their data (GDPR right to be forgotten).
    """
    serializer_class = DataDeletionRequestSerializer
    permission_classes = [permissions.IsAuthenticated, IsVerifiedUser, IsActiveUser]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['user', 'status', 'request_date']
    ordering_fields = ['request_date']
    ordering = ['-request_date']  # Default ordering

    def get_queryset(self):
        """
        Return deletion requests based on user role:
        - Admins can see all requests
        - Regular users can only see their own requests
        """
        user = self.request.user
        if user.is_admin():
            return DataDeletionRequest.objects.all()
        return DataDeletionRequest.objects.filter(user=user)

    def perform_create(self, serializer):
        """
        Create a new deletion request.
        If no user is provided, use the current authenticated user.
        """
        user = serializer.validated_data.get('user', self.request.user)
        serializer.save(user=user)

    @action(detail=False, methods=['post'])
    def request_deletion(self, request):
        """
        Request deletion of the current user's data.

        This endpoint allows requesting data deletion for the current user.

        Parameters:
            request (Request): The request object

        Returns:
            Response: A JSON response containing the created request data
        """
        data = {'user': request.user.id, 'email': request.user.email}

        serializer = self.get_serializer(data=data)
        if serializer.is_valid():
            deletion_request = serializer.save(user=request.user)

            # Log the data deletion request
            log_data_deletion_request(
                user=request.user,
                request_data={
                    'request_id': deletion_request.id,
                    'email': deletion_request.email,
                    'status': deletion_request.status
                },
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT')
            )

            return api_response(
                data=serializer.data,
                message="Data deletion request submitted successfully",
                success=True,
                request=request
            )
        return api_response(
            data=serializer.errors,
            message="Failed to submit data deletion request",
            success=False,
            status_code=status.HTTP_400_BAD_REQUEST,
            request=request
        )

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated, IsAdmin])
    def process_request(self, request, pk=None):
        """
        Process a data deletion request.

        This endpoint allows admins to update the status of a deletion request.

        Parameters:
            request (Request): The request object
            pk (int): The primary key of the deletion request

        Request Body:
            status (str): The new status of the request
            notes (str, optional): Notes about the processing

        Returns:
            Response: A JSON response containing the updated request data
        """
        deletion_request = self.get_object()
        status_value = request.data.get('status')
        notes = request.data.get('notes', '')

        if status_value not in [s[0] for s in DataDeletionRequest.STATUS_CHOICES]:
            return api_response(
                data={"status": ["Invalid status value"]},
                message="Invalid status value",
                success=False,
                status_code=status.HTTP_400_BAD_REQUEST,
                request=request
            )

        old_status = deletion_request.status
        deletion_request.status = status_value
        deletion_request.notes = notes

        if status_value == 'completed':
            deletion_request.completion_date = timezone.now()

        deletion_request.save()

        # Log the appropriate activity based on the status change
        if status_value == 'processing' and old_status != 'processing':
            log_data_deletion_process(
                user=deletion_request.user,
                request_id=deletion_request.id,
                admin_user=request.user,
                notes=notes
            )
        elif status_value == 'completed' and old_status != 'completed':
            log_data_deletion_complete(
                user=deletion_request.user,
                request_id=deletion_request.id,
                admin_user=request.user,
                notes=notes
            )

        serializer = self.get_serializer(deletion_request)
        return api_response(
            data=serializer.data,
            message="Deletion request updated successfully",
            success=True,
            request=request
        )

class DataExportRequestViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing data export requests.

    Allows users to request export of their data (GDPR right to data portability).
    """
    serializer_class = DataExportRequestSerializer
    permission_classes = [permissions.IsAuthenticated, IsVerifiedUser, IsActiveUser]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['user', 'status', 'format', 'request_date']
    ordering_fields = ['request_date']
    ordering = ['-request_date']  # Default ordering

    def get_queryset(self):
        """
        Return export requests based on user role:
        - Admins can see all requests
        - Regular users can only see their own requests
        """
        user = self.request.user
        if user.is_admin():
            return DataExportRequest.objects.all()
        return DataExportRequest.objects.filter(user=user)

    def perform_create(self, serializer):
        """
        Create a new export request.
        If no user is provided, use the current authenticated user.
        """
        user = serializer.validated_data.get('user', self.request.user)
        serializer.save(user=user)

    @action(detail=False, methods=['post'])
    def request_export(self, request):
        """
        Request export of the current user's data.

        This endpoint allows requesting data export for the current user.

        Parameters:
            request (Request): The request object

        Request Body:
            format (str, optional): The format of the export (json, csv, xml)

        Returns:
            Response: A JSON response containing the created request data
        """
        data = {
            'user': request.user.id,
            'format': request.data.get('format', 'json')
        }

        serializer = self.get_serializer(data=data)
        if serializer.is_valid():
            export_request = serializer.save(user=request.user)

            # Log the data export request
            log_data_export_request(
                user=request.user,
                request_data={
                    'request_id': export_request.id,
                    'format': export_request.format,
                    'status': export_request.status
                },
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT')
            )

            return api_response(
                data=serializer.data,
                message="Data export request submitted successfully",
                success=True,
                request=request
            )
        return api_response(
            data=serializer.errors,
            message="Failed to submit data export request",
            success=False,
            status_code=status.HTTP_400_BAD_REQUEST,
            request=request
        )

    @action(detail=True, methods=['get'])
    def download_export(self, request, pk=None):
        """
        Download the exported data.

        This endpoint allows users to download their exported data.

        Parameters:
            request (Request): The request object
            pk (int): The primary key of the export request

        Returns:
            Response: The exported data in the requested format
        """
        export_request = self.get_object()

        # Check if the request is completed
        if export_request.status != 'completed':
            return api_response(
                data={"status": ["Export not ready"]},
                message="Export is not ready for download",
                success=False,
                status_code=status.HTTP_400_BAD_REQUEST,
                request=request
            )

        # Check if the export has expired
        if export_request.expiry_date and export_request.expiry_date < timezone.now():
            return api_response(
                data={"status": ["Export expired"]},
                message="Export has expired",
                success=False,
                status_code=status.HTTP_400_BAD_REQUEST,
                request=request
            )

        # Log the download activity
        log_data_export_complete(
            user=request.user,
            request_id=export_request.id,
            notes="User downloaded their exported data"
        )

        # Get the user's data
        user = export_request.user
        user_data = {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'date_joined': user.date_joined.isoformat(),
            'last_login': user.last_login.isoformat() if user.last_login else None,
            'is_active': user.is_active,
            'is_verified': user.is_verified,
            'role': user.role,
            'bio': user.bio,
        }

        # Add related data
        user_data['activities'] = list(user.activities.values())
        user_data['consents'] = list(user.data_processing_consents.values())

        # Return the data in the requested format
        if export_request.format == 'json':
            response = HttpResponse(json.dumps(user_data, indent=4), content_type='application/json')
            response['Content-Disposition'] = f'attachment; filename="{user.username}_data_export.json"'
            return response

        elif export_request.format == 'csv':
            response = HttpResponse(content_type='text/csv')
            response['Content-Disposition'] = f'attachment; filename="{user.username}_data_export.csv"'

            writer = csv.writer(response)
            writer.writerow(user_data.keys())
            writer.writerow(user_data.values())

            return response

        elif export_request.format == 'xml':
            # Simple XML format
            xml_data = '<?xml version="1.0" encoding="UTF-8" ?>\n'
            xml_data += '<user_data>\n'

            for key, value in user_data.items():
                if isinstance(value, list):
                    xml_data += f'  <{key}>\n'
                    for item in value:
                        xml_data += f'    <item>\n'
                        for k, v in item.items():
                            xml_data += f'      <{k}>{v}</{k}>\n'
                        xml_data += f'    </item>\n'
                    xml_data += f'  </{key}>\n'
                else:
                    xml_data += f'  <{key}>{value}</{key}>\n'

            xml_data += '</user_data>'

            response = HttpResponse(xml_data, content_type='application/xml')
            response['Content-Disposition'] = f'attachment; filename="{user.username}_data_export.xml"'
            return response

        else:
            return api_response(
                data={"format": ["Unsupported format"]},
                message="Unsupported export format",
                success=False,
                status_code=status.HTTP_400_BAD_REQUEST,
                request=request
            )

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated, IsAdmin])
    def process_request(self, request, pk=None):
        """
        Process a data export request.

        This endpoint allows admins to update the status of an export request.

        Parameters:
            request (Request): The request object
            pk (int): The primary key of the export request

        Request Body:
            status (str): The new status of the request

        Returns:
            Response: A JSON response containing the updated request data
        """
        export_request = self.get_object()
        status_value = request.data.get('status')
        notes = request.data.get('notes', '')

        if status_value not in [s[0] for s in DataExportRequest.STATUS_CHOICES]:
            return api_response(
                data={"status": ["Invalid status value"]},
                message="Invalid status value",
                success=False,
                status_code=status.HTTP_400_BAD_REQUEST,
                request=request
            )

        old_status = export_request.status
        export_request.status = status_value

        if status_value == 'completed':
            export_request.completion_date = timezone.now()
            # Set expiry date to 30 days from now
            export_request.expiry_date = timezone.now() + timedelta(days=30)

        export_request.save()

        # Log the appropriate activity based on the status change
        if status_value == 'processing' and old_status != 'processing':
            log_data_export_process(
                user=export_request.user,
                request_id=export_request.id,
                admin_user=request.user,
                notes=notes
            )
        elif status_value == 'completed' and old_status != 'completed':
            log_data_export_complete(
                user=export_request.user,
                request_id=export_request.id,
                admin_user=request.user,
                notes=notes
            )

        serializer = self.get_serializer(export_request)
        return api_response(
            data=serializer.data,
            message="Export request updated successfully",
            success=True,
            request=request
        )
