from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import AdminTokenObtainPairSerializer
from rest_framework.throttling import AnonRateThrottle
from users.throttles import AdminRateThrottle


class AdminTokenObtainPairView(TokenObtainPairView):
    """
    Custom token view for admin authentication.
    Uses the AdminTokenObtainPairSerializer to ensure only admin users can obtain tokens.
    """
    serializer_class = AdminTokenObtainPairSerializer
    throttle_classes = [AnonRateThrottle, AdminRateThrottle]