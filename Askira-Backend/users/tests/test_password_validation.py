from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from ..models import User
from ..serializers import UserRegisterSerializer

class PasswordValidationTests(TestCase):
    """
    Test cases for password validation during user registration and password reset.
    """
    
    def setUp(self):
        self.client = APIClient()
        self.register_url = reverse('register')
        self.valid_user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'Test@1234',
            'terms_accepted': True,
            'privacy_accepted': True,
        }
    
    def test_password_too_short(self):
        """Test that passwords shorter than 8 characters are rejected."""
        data = self.valid_user_data.copy()
        data['password'] = 'Short1!'
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('password', response.data.get('errors', {}))
    
    def test_password_no_digit(self):
        """Test that passwords without digits are rejected."""
        data = self.valid_user_data.copy()
        data['password'] = 'NoDigits@'
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('password', response.data.get('errors', {}))
    
    def test_password_no_uppercase(self):
        """Test that passwords without uppercase letters are rejected."""
        data = self.valid_user_data.copy()
        data['password'] = 'nouppercase1@'
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('password', response.data.get('errors', {}))
    
    def test_password_no_special_char(self):
        """Test that passwords without special characters are rejected."""
        data = self.valid_user_data.copy()
        data['password'] = 'NoSpecialChar1'
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('password', response.data.get('errors', {}))
    
    def test_valid_password(self):
        """Test that a valid password is accepted."""
        response = self.client.post(self.register_url, self.valid_user_data, format='json')
        self.assertNotEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
    def test_serializer_validation(self):
        """Test the serializer's password validation directly."""
        serializer = UserRegisterSerializer()
        
        # Test valid password
        valid_password = 'Valid@1234'
        self.assertEqual(serializer.validate_password(valid_password), valid_password)
        
        # Test invalid passwords
        with self.assertRaises(Exception):
            serializer.validate_password('short1!')  # Too short
            
        with self.assertRaises(Exception):
            serializer.validate_password('NoDigits@')  # No digits
            
        with self.assertRaises(Exception):
            serializer.validate_password('nouppercase1@')  # No uppercase
            
        with self.assertRaises(Exception):
            serializer.validate_password('NoSpecialChar1')  # No special char