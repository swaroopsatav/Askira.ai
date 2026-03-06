from django.test import TestCase
from django.contrib.auth import get_user_model
from allauth.socialaccount.models import SocialAccount, SocialApp, SocialToken
from users.adapters import CustomSocialAccountAdapter
from unittest.mock import MagicMock

User = get_user_model()

class SocialAuthTest(TestCase):
    def setUp(self):
        # Create a test user
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='password123'
        )
        
        # Create a social app for testing
        self.social_app = SocialApp.objects.create(
            provider='google',
            name='Google',
            client_id='test-client-id',
            secret='test-secret'
        )
        
    def test_social_auth_sets_student_role(self):
        """Test that social authentication sets the user role to STUDENT."""
        # Create a mock request
        request = MagicMock()
        
        # Create a mock sociallogin
        sociallogin = MagicMock()
        sociallogin.user = User(
            username='socialuser',
            email='social@example.com'
        )
        
        # Create the adapter
        adapter = CustomSocialAccountAdapter()
        
        # Call the save_user method
        user = adapter.save_user(request, sociallogin)
        
        # Assert that the user role is set to STUDENT
        self.assertEqual(user.role, User.STUDENT)
        self.assertTrue(user.is_verified)
        
        # Clean up
        user.delete()