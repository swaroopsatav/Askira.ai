from rest_framework.response import Response

class APIResponseMixin:
    def success_response(self, message="", data=None, status_code=200):
        return Response({"message": message, "data": data}, status=status_code)

    def error_response(self, message="", status_code=400):
        return Response({"error": message}, status=status_code)
