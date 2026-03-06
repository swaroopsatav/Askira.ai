from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from allauth.socialaccount.providers.google.views import GoogleOAuth2Adapter
from allauth.socialaccount.providers.facebook.views import FacebookOAuth2Adapter
from allauth.socialaccount.providers.oauth2.client import OAuth2Client
from dj_rest_auth.registration.views import SocialLoginView
from allauth.account.models import EmailAddress
from allauth.socialaccount.models import SocialAccount
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils import timezone


from .models import User
from .serializers import GoogleLoginSerializer, FacebookLoginSerializer
from .utils import api_response
from .views.profile_views import ProfileView
import logging
from django.conf import settings
import requests
from django.http import HttpResponse

# Configure callback URLs from settings (using HTTPS)
GOOGLE_CALLBACK_URL = getattr(settings, 'GOOGLE_CALLBACK_URL', 'https://localhost:5173/google-callback')
FACEBOOK_CALLBACK_URL = getattr(settings, 'FACEBOOK_CALLBACK_URL', 'https://localhost:5173/facebook-callback')

logger = logging.getLogger(__name__)


class SocialLoginBaseView(SocialLoginView):
    """
    Base class for social login views with common functionality.
    """

    def get_client_ip(self, request):
        """
        Get the client IP address from the request.
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class GoogleLoginView(SocialLoginBaseView):
    """
    View for handling Google OAuth2 authentication with Access Token.
    """
    adapter_class = GoogleOAuth2Adapter
    client_class = OAuth2Client
    callback_url = GOOGLE_CALLBACK_URL
    serializer_class = GoogleLoginSerializer

    def post(self, request, *args, **kwargs):
        try:
            access_token = request.data.get("access_token")
            if not access_token:
                raise ValueError("Access token is required")

            try:
                response = requests.get(
                    f"https://www.googleapis.com/oauth2/v3/tokeninfo?access_token={access_token}"
                )

                if response.status_code != 200:
                    raise ValueError("Invalid access token")

                token_info = response.json()
                if 'email' not in token_info:
                    raise ValueError("Email not found in token info")

                email = token_info['email']
                # Get role from request data, default to Student if not specified
                role = request.data.get('role', User.STUDENT)

                # Validate role
                if role not in dict(User.ROLE_CHOICES).keys():
                    role = User.STUDENT

                user, created = User.objects.get_or_create(
                    email=email,
                    defaults={
                        "username": email.split('@')[0],
                        "is_active": True,
                        "role": role
                    }
                )

                refresh = RefreshToken.for_user(user)
                is_new_user = created

                profile_view = ProfileView()
                completion_data = profile_view.update_profile_completion(user)

                UserActivity.objects.create(
                    user=user,
                    activity_type=UserActivity.REGISTER if is_new_user else UserActivity.LOGIN,
                    description=f"User {'registered' if is_new_user else 'logged in'} via Google",
                    ip_address=self.get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    data={
                        'provider': 'google',
                        'is_new_user': is_new_user,
                        'profile_completion': completion_data
                    }
                )

                logger.info(f"Google login successful for user: {user.username} (ID: {user.id})")

                return api_response(
                    data={
                        'access': str(refresh.access_token),
                        'refresh': str(refresh),
                        'user': {
                            'email': user.email,
                            'username': user.username,
                            'role': user.role,
                            'profile_completion_percentage': user.profile_completion_percentage,
                            'profile_incomplete_fields': user.profile_incomplete_fields,
                            'is_new_user': is_new_user
                        }
                    },
                    message="Google login successful",
                    status_code=status.HTTP_200_OK,
                    request=request
                )
            except ValueError as e:
                logger.error(f"Invalid Google Access Token: {e}")
                return api_response(
                    message=str(e),
                    status_code=status.HTTP_400_BAD_REQUEST,
                    success=False,
                    request=request
                )
            except requests.RequestException as e:
                logger.error(f"Error validating Google token: {e}")
                return api_response(
                    message="Error validating Google token",
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    success=False,
                    request=request
                )

        except Exception as e:
            logger.error(f"Google login error: {str(e)}")
            return api_response(
                message="Google login failed",
                status_code=status.HTTP_400_BAD_REQUEST,
                success=False,
                request=request
            )


class FacebookLoginView(SocialLoginBaseView):
    adapter_class = FacebookOAuth2Adapter
    client_class = OAuth2Client
    callback_url = FACEBOOK_CALLBACK_URL
    serializer_class = FacebookLoginSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        access_token = serializer.validated_data.get("access_token")
        email = request.data.get("email")

        if not email:
            return api_response(
                message="Email is required",
                status_code=status.HTTP_400_BAD_REQUEST,
                success=False,
                request=request
            )

        user_exists = False
        try:
            user = User.objects.get(email=email)
            user_exists = True
        except User.DoesNotExist:
            pass

        try:
            response = super().post(request, *args, **kwargs)  # keep this only if super().post works with JSON
            user = request.user

            # If this is a new user, set their role to Student by default or use the provided role
            if not user_exists:
                # Get role from request data, default to Student if not specified
                role = request.data.get('role', User.STUDENT)

                # Validate role
                if role not in dict(User.ROLE_CHOICES).keys():
                    role = User.STUDENT

                # Set the user's role
                user.role = role
                user.save(update_fields=['role'])

        except Exception as e:
            logger.exception("Error in Facebook login via dj-rest-auth")
            return api_response(
                message="Facebook login failed: " + str(e),
                status_code=status.HTTP_400_BAD_REQUEST,
                success=False,
                request=request
            )

        is_new_user = not user_exists

        # Optional: update profile or log activity
        profile_view = ProfileView()
        completion_data = profile_view.update_profile_completion(user)

        UserActivity.objects.create(
            user=user,
            activity_type=UserActivity.REGISTER if is_new_user else UserActivity.LOGIN,
            description=f"User {'registered' if is_new_user else 'logged in'} via Facebook",
            ip_address=self.get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            data={
                'provider': 'facebook',
                'is_new_user': is_new_user,
                'profile_completion': completion_data
            }
        )

        response_data = response.data
        response_data.update({
            'user': {
                'email': user.email,
                'username': user.username,
                'role': user.role,
                'profile_completion_percentage': user.profile_completion_percentage,
                'profile_incomplete_fields': user.profile_incomplete_fields,
                'is_new_user': is_new_user
            }
        })

        return api_response(
            data=response_data,
            message="Facebook login successful",
            status_code=status.HTTP_200_OK,
            request=request
        )


class SocialAccountsView(APIView):
    """
    View for retrieving a user's connected social accounts.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        user = request.user

        try:
            # Get all social accounts for this user
            social_accounts = SocialAccount.objects.filter(user=user)

            # Format the accounts data
            accounts_data = [{
                'provider': account.provider,
                'uid': account.uid,
                'date_connected': account.date_joined.isoformat() if hasattr(account, 'date_joined') else None,
                'last_login': account.last_login.isoformat() if hasattr(account, 'last_login') else None
            } for account in social_accounts]

            return api_response(
                data={'social_accounts': accounts_data},
                message="Social accounts retrieved successfully",
                status_code=status.HTTP_200_OK,
                request=request
            )

        except Exception as e:
            logger.error(f"Error retrieving social accounts: {str(e)}")
            return api_response(
                message="Error retrieving social accounts",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                success=False,
                request=request
            )


class FacebookDisconnectView(APIView):
    """
    View for disconnecting a Facebook account from a user's profile.
    This will delete the SocialAccount record associated with the user's Facebook account.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        user = request.user

        try:
            # Find the Facebook social account for this user
            social_account = SocialAccount.objects.filter(
                user=user,
                provider='facebook'
            ).first()

            if not social_account:
                return api_response(
                    message="No Facebook account connected to this user",
                    status_code=status.HTTP_404_NOT_FOUND,
                    success=False,
                    request=request
                )

            # Store account info for logging
            account_info = {
                'provider': social_account.provider,
                'uid': social_account.uid,
                'date_connected': social_account.date_joined.isoformat() if hasattr(social_account, 'date_joined') else None
            }

            # Delete the social account
            social_account.delete()

            # Log the activity
            UserActivity.objects.create(
                user=user,
                activity_type=UserActivity.ACCOUNT_UPDATE,
                description="User disconnected Facebook account",
                ip_address=request.META.get('REMOTE_ADDR', ''),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                data={
                    'action': 'facebook_disconnect',
                    'account_info': account_info
                }
            )

            logger.info(f"Facebook account disconnected for user: {user.username} (ID: {user.id})")

            return api_response(
                message="Facebook account successfully disconnected",
                status_code=status.HTTP_200_OK,
                request=request
            )

        except Exception as e:
            logger.error(f"Error disconnecting Facebook account: {str(e)}")
            return api_response(
                message="Error disconnecting Facebook account",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                success=False,
                request=request
            )


class FacebookPageDataDeletionView(APIView):
    """
    View for handling Facebook Page data deletion requests.
    This endpoint is required by Facebook's Platform Policy for apps that integrate with Facebook Pages.
    """
    permission_classes = [AllowAny]  # Allow anyone to access this endpoint

    def post(self, request, *args, **kwargs):
        try:
            # Get the user if authenticated
            user = request.user if request.user.is_authenticated else None

            # Log the data deletion request
            logger = logging.getLogger(__name__)
            logger.info(f"Facebook Page data deletion request received. User: {user.username if user else 'Anonymous'}")

            if user:
                # Find the Facebook social account for this user
                social_account = SocialAccount.objects.filter(
                    user=user,
                    provider='facebook'
                ).first()

                if social_account:
                    # Store account info for logging
                    account_info = {
                        'provider': social_account.provider,
                        'uid': social_account.uid,
                        'date_connected': social_account.date_joined.isoformat() if hasattr(social_account, 'date_joined') else None
                    }

                    # Delete the social account
                    social_account.delete()

                    # Log the activity
                    UserActivity.objects.create(
                        user=user,
                        activity_type=UserActivity.ACCOUNT_UPDATE,
                        description="User requested Facebook Page data deletion",
                        ip_address=request.META.get('REMOTE_ADDR', ''),
                        user_agent=request.META.get('HTTP_USER_AGENT', ''),
                        data={
                            'action': 'facebook_page_data_deletion',
                            'account_info': account_info
                        }
                    )

                    logger.info(f"Facebook Page data deleted for user: {user.username} (ID: {user.id})")

                    return api_response(
                        message="Facebook Page data successfully deleted",
                        status_code=status.HTTP_200_OK,
                        request=request
                    )
                else:
                    # No Facebook account found, but still return success
                    return api_response(
                        message="No Facebook Page data found to delete",
                        status_code=status.HTTP_200_OK,
                        request=request
                    )
            else:
                # For anonymous users, just return success
                return api_response(
                    message="Facebook Page data deletion request received",
                    status_code=status.HTTP_200_OK,
                    request=request
                )

        except Exception as e:
            logger = logging.getLogger(__name__)
            logger.error(f"Error processing Facebook Page data deletion: {str(e)}")
            return api_response(
                message="Error processing Facebook Page data deletion request",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                success=False,
                request=request
            )

    def get(self, request, *args, **kwargs):
        """
        Facebook requires a GET endpoint that returns a specific confirmation message.
        This is used by Facebook to verify the data deletion URL.
        """
        confirmation_code = request.GET.get('confirmation_code', '')
        if confirmation_code:
            return HttpResponse(f"Facebook Page data deletion request received. Confirmation code: {confirmation_code}")
        return HttpResponse("This is the Facebook Page data deletion endpoint.")
