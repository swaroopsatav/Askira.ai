# Import views from the views package
from .views.auth_views import CustomTokenObtainPairView, RegisterView, LogoutView
from .views.profile_views import ProfileView
from .views.password_views import PasswordResetRequestView, PasswordResetConfirmView, get_user_by_email
from .views.email_views import EmailVerificationView, ResendVerificationEmailView
from .views.user_list_views import UserListView
