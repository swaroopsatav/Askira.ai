"""
Views for Multi-Factor Authentication (MFA) in the Askira project.

This module provides views for MFA setup, verification, and authentication.
"""

from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import GenericAPIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils.translation import gettext_lazy as _
from django.http import HttpResponse
from .mfa_serializers import (
    MFAEnableSerializer, MFAVerifySerializer, MFADisableSerializer,
    MFALoginSerializer, MFABackupCodesSerializer
)
from .mfa import generate_totp_uri, generate_qr_code_image


class MFAEnableView(GenericAPIView):
    """
    View for initiating MFA setup.
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = MFAEnableSerializer

    def post(self, request, *args, **kwargs):
        """
        Initiate MFA setup for the authenticated user.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = serializer.save()
        return Response(result, status=status.HTTP_200_OK)


class MFAVerifyView(GenericAPIView):
    """
    View for verifying MFA setup.
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = MFAVerifySerializer

    def post(self, request, *args, **kwargs):
        """
        Verify MFA setup and enable MFA for the authenticated user.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = serializer.save()
        return Response(result, status=status.HTTP_200_OK)


class MFADisableView(GenericAPIView):
    """
    View for disabling MFA.
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = MFADisableSerializer

    def post(self, request, *args, **kwargs):
        """
        Disable MFA for the authenticated user.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = serializer.save()
        return Response(result, status=status.HTTP_200_OK)


class MFALoginView(GenericAPIView):
    """
    View for MFA login verification.
    """
    permission_classes = [permissions.AllowAny]
    serializer_class = MFALoginSerializer

    def post(self, request, *args, **kwargs):
        """
        Verify MFA code during login and return JWT tokens.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Get the user from the serializer
        user = getattr(serializer, 'user', None)
        if user is None:
            return Response(
                {'detail': _('Invalid MFA code.')},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)

        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user_id': user.id,
            'username': user.username,
            'email': user.email,
        }, status=status.HTTP_200_OK)


class MFABackupCodesView(GenericAPIView):
    """
    View for generating new backup codes.
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = MFABackupCodesSerializer

    def post(self, request, *args, **kwargs):
        """
        Generate new backup codes for the authenticated user.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = serializer.save()
        return Response(result, status=status.HTTP_200_OK)


class MFAQRCodeView(APIView):
    """
    View for generating QR code for TOTP setup.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        """
        Generate QR code for TOTP setup.
        """
        user = request.user

        # Check if MFA setup is in progress
        if not getattr(user, 'mfa_secret', None) or not getattr(user, 'mfa_method', None) == 'totp':
            return Response({
                'detail': _('TOTP setup not in progress.')
            }, status=status.HTTP_400_BAD_REQUEST)

        # Generate QR code
        uri = generate_totp_uri(user.mfa_secret, user.username)
        qr_code = generate_qr_code_image(uri)

        # Return the QR code as an image
        response = HttpResponse(qr_code, content_type='image/png')
        response['Content-Disposition'] = 'inline; filename="qrcode.png"'
        return response


class MFAStatusView(APIView):
    """
    View for checking MFA status.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        """
        Get MFA status for the authenticated user.
        """
        user = request.user

        return Response({
            'mfa_enabled': getattr(user, 'mfa_enabled', False),
            'mfa_method': getattr(user, 'mfa_method', None),
            'has_backup_codes': bool(getattr(user, 'mfa_backup_codes', None)),
        }, status=status.HTTP_200_OK)
