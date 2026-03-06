from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

class SendEmailView(APIView):
    def post(self, request):
        data = request.data

        # Defensive: handle if data is not a dict (e.g., string or list)
        if not isinstance(data, dict):
            return Response({
                "success": False,
                "message": "Expected a JSON object with keys, got a string or invalid format.",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)

        email = data.get("email")
        if not email:
            return Response({
                "success": False,
                "message": "Email field is required.",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)

        # ... continue your logic, e.g., send the email ...
        return Response({"success": True, "message": "Email sent!"})