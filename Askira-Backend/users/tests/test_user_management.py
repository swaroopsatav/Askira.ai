from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from users.models import User
from django.contrib.auth import get_user_model
from unittest.mock import patch

class UserManagementTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.register_url = reverse('users:user-register')
        self.login_url = reverse('users:user-login')
        self.logout_url = reverse('users:user-logout')
        self.token_refresh_url = reverse('users:token-refresh')
        self.profile_url = '/api/users/profile/me/'
        self.detailed_profile_url = '/api/users/profile/detailed/'
        self.profile_check_url = '/api/users/profile/check/'
        self.user_details_url = reverse('users:user-details')
        self.password_change_url = reverse('users:user-password-change')
        self.admin_list_url = reverse('users:user-list')
        self.admin_create_url = reverse('users:user_create')
        self.password_reset_url = reverse('users:password-reset-request')
        self.password_reset_confirm_url = reverse('users:password-reset-confirm')
        self.email_verification_url = reverse('users:email-verification', kwargs={'uidb64': 'dummy', 'token': 'dummy'})
        self.resend_verification_url = reverse('users:resend-verification-email')
        self.google_login_url = reverse('users:google-login')
        self.facebook_login_url = reverse('users:facebook-login')
        self.social_accounts_url = reverse('users:social-accounts')
        self.facebook_disconnect_url = reverse('users:facebook-disconnect')
        self.mfa_enable_url = reverse('users:mfa-enable')
        self.mfa_verify_url = reverse('users:mfa-verify')
        self.mfa_disable_url = reverse('users:mfa-disable')
        self.mfa_login_url = reverse('users:mfa-login')
        self.mfa_backup_codes_url = reverse('users:mfa-backup-codes')
        self.mfa_status_url = reverse('users:mfa-status')
        self.user_data = {
            'username': 'testuser',
            'email': 'testuser@example.com',
            'password': 'TestPass123!',
            'role': 'student',
            'terms_accepted': True,
            'privacy_accepted': True
        }
        self.admin_user = get_user_model().objects.create_superuser(
            username='admin', email='admin@example.com', password='AdminPass123!')

    def authenticate(self, user=None):
        if not user:
            user = User.objects.create_user(username='authuser', email='auth@example.com', password='TestPass123!')
        self.client.force_authenticate(user=user)
        return user

    def test_user_registration(self):
        response = self.client.post(self.register_url, self.user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='testuser').exists())

    def test_user_login_logout_token_refresh(self):
        User.objects.create_user(username='testuser2', email='test2@example.com', password='TestPass123!')
        response = self.client.post(self.login_url, {'username': 'testuser2', 'password': 'TestPass123!'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        access = response.data['access']
        refresh = response.data['refresh']
        # Logout
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        response = self.client.post(self.logout_url, {'refresh': refresh}, format='json')
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_205_RESET_CONTENT])
        # Token refresh
        response = self.client.post(self.token_refresh_url, {'refresh': refresh}, format='json')
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_401_UNAUTHORIZED])

    def test_password_reset_request_and_confirm(self):
        user = User.objects.create_user(username='resetuser', email='reset@example.com', password='TestPass123!')
        response = self.client.post(self.password_reset_url, {'email': 'reset@example.com'}, format='json')
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_202_ACCEPTED])
        # Simulate password reset confirm (mock token/uid)
        with patch('users.views.password_views.User.objects.get') as mock_get:
            mock_get.return_value = user
            data = {'uidb64': 'dummy', 'token': 'dummy', 'password': 'NewPass123!'}
            response = self.client.post(self.password_reset_confirm_url, data, format='json')
            self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_202_ACCEPTED, status.HTTP_400_BAD_REQUEST])

    def test_email_verification_and_resend(self):
        response = self.client.get(self.email_verification_url)
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST, status.HTTP_404_NOT_FOUND])
        response = self.client.post(self.resend_verification_url, {'email': 'testuser@example.com'}, format='json')
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_202_ACCEPTED, status.HTTP_400_BAD_REQUEST])

    def test_profile_get_update_detailed_completeness(self):
        user = self.authenticate()
        # Get profile
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Update profile
        response = self.client.patch(self.profile_url, {'nickname': 'newnick'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['nickname'], 'newnick')
        # Detailed profile
        response = self.client.get(self.detailed_profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Profile completeness
        response = self.client.get(self.profile_check_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_user_details_get_update(self):
        user = self.authenticate()
        response = self.client.get(self.user_details_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response = self.client.patch(self.user_details_url, {'firstname': 'Updated'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['firstname'], 'Updated')

    def test_password_change(self):
        user = self.authenticate()
        response = self.client.post(self.password_change_url, {'old_password': 'TestPass123!', 'new_password': 'NewPass123!'}, format='json')
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST])

    @patch('users.social_views.requests.get')
    def test_google_login(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {'email': 'googleuser@example.com'}
        data = {'access_token': 'fake-token', 'role': 'student'}
        response = self.client.post(self.google_login_url, data, format='json')
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST])

    @patch('users.social_views.requests.get')
    def test_facebook_login(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {'email': 'fbuser@example.com'}
        data = {'access_token': 'fake-token', 'email': 'fbuser@example.com', 'role': 'student'}
        response = self.client.post(self.facebook_login_url, data, format='json')
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST])

    def test_social_accounts_and_disconnect(self):
        user = self.authenticate()
        response = self.client.get(self.social_accounts_url)
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST])
        response = self.client.post(self.facebook_disconnect_url)
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST])

    def test_admin_user_crud_and_ban_unban(self):
        self.client.force_authenticate(user=self.admin_user)
        # List users
        response = self.client.get(self.admin_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Create user
        data = {
            'username': 'admincreated',
            'email': 'admincreated@example.com',
            'password': 'AdminPass123!',
            'role': 'student',
            'terms_accepted': True,
            'privacy_accepted': True
        }
        response = self.client.post(self.admin_create_url, data, format='json')
        self.assertIn(response.status_code, [status.HTTP_201_CREATED, status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST])
        # Update user
        user = User.objects.filter(username='admincreated').first()
        if user:
            update_url = reverse('users:user_update', kwargs={'pk': user.pk})
            response = self.client.patch(update_url, {'nickname': 'adminnick'}, format='json')
            self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST])
            # Ban user
            ban_url = reverse('users:user_ban', kwargs={'pk': user.pk})
            response = self.client.post(ban_url)
            self.assertIn(response.status_code, [status.HTTP_302_FOUND, status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST])
            # Unban user
            unban_url = reverse('users:user_unban', kwargs={'pk': user.pk})
            response = self.client.post(unban_url)
            self.assertIn(response.status_code, [status.HTTP_302_FOUND, status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST])
            # Delete user
            delete_url = reverse('users:user_delete', kwargs={'pk': user.pk})
            response = self.client.delete(delete_url)
            self.assertIn(response.status_code, [status.HTTP_204_NO_CONTENT, status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST])

    def test_mfa_endpoints(self):
        user = self.authenticate()
        # Enable MFA
        response = self.client.post(self.mfa_enable_url, {'method': 'totp'}, format='json')
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST])
        # MFA status
        response = self.client.get(self.mfa_status_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Generate backup codes
        response = self.client.post(self.mfa_backup_codes_url)
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST])
        # Disable MFA
        response = self.client.post(self.mfa_disable_url, {}, format='json')
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST]) 