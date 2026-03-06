from rest_framework import serializers
from .models import DataProcessingConsent, DataDeletionRequest, DataExportRequest
from users.serializers import UserSerializer

class DataProcessingConsentSerializer(serializers.ModelSerializer):
    """
    Serializer for the DataProcessingConsent model.
    """
    user_details = UserSerializer(source='user', read_only=True)
    
    class Meta:
        model = DataProcessingConsent
        fields = [
            'id', 'user', 'user_details', 'terms_accepted', 'privacy_accepted',
            'ip_address', 'user_agent', 'consent_date'
        ]
        read_only_fields = ['id', 'consent_date']
        
    def create(self, validated_data):
        """
        Create a new DataProcessingConsent instance.
        """
        # Get the IP address and user agent from the request
        request = self.context.get('request')
        if request:
            validated_data['ip_address'] = self.get_client_ip(request)
            validated_data['user_agent'] = request.META.get('HTTP_USER_AGENT', '')
            
        return super().create(validated_data)
    
    def get_client_ip(self, request):
        """
        Get the client IP address from the request.
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

class DataDeletionRequestSerializer(serializers.ModelSerializer):
    """
    Serializer for the DataDeletionRequest model.
    """
    user_details = UserSerializer(source='user', read_only=True)
    
    class Meta:
        model = DataDeletionRequest
        fields = [
            'id', 'user', 'user_details', 'email', 'request_date',
            'status', 'completion_date', 'notes'
        ]
        read_only_fields = ['id', 'request_date', 'status', 'completion_date']
        
    def create(self, validated_data):
        """
        Create a new DataDeletionRequest instance.
        """
        # Set the email from the user if not provided
        if 'email' not in validated_data and 'user' in validated_data:
            validated_data['email'] = validated_data['user'].email
            
        return super().create(validated_data)

class DataExportRequestSerializer(serializers.ModelSerializer):
    """
    Serializer for the DataExportRequest model.
    """
    user_details = UserSerializer(source='user', read_only=True)
    
    class Meta:
        model = DataExportRequest
        fields = [
            'id', 'user', 'user_details', 'request_date', 'status',
            'format', 'completion_date', 'download_url', 'expiry_date'
        ]
        read_only_fields = ['id', 'request_date', 'status', 'completion_date', 'download_url', 'expiry_date']