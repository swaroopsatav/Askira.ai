from rest_framework.decorators import permission_classes, api_view, throttle_classes
from rest_framework.permissions import AllowAny
from rest_framework import status
import logging
from rest_framework.decorators import api_view, renderer_classes
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response
from rest_framework.parsers import JSONParser
import json
from .throttles import MetricsRateThrottle
import json
import logging
from rest_framework.decorators import api_view, permission_classes, throttle_classes, renderer_classes
from rest_framework.permissions import AllowAny
from rest_framework.parsers import JSONParser
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response
from rest_framework import status
from rest_framework.throttling import UserRateThrottle  # or your MetricsRateThrottle

logger = logging.getLogger(__name__)

@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
@throttle_classes([MetricsRateThrottle])
@renderer_classes([JSONRenderer])
def metrics_view(request, version=None, *args, **kwargs):
    try:
        if request.method == 'POST':
            try:
                data = JSONParser().parse(request)
            except Exception as e:
                logger.error(f"JSON parsing error: {str(e)}")
                try:
                    data = json.loads(request.body.decode('utf-8'))
                except Exception as e2:
                    logger.error(f"Fallback JSON decode error: {str(e2)}")
                    return Response({"status": "error", "message": "Invalid data format. Expected JSON."}, status=status.HTTP_400_BAD_REQUEST)

            logger.info(f"Received metrics data: {data}")
            return Response({"status": "success", "message": "Metrics received"}, status=status.HTTP_200_OK)

        else:  # GET request
            return Response({"status": "success", "message": "Metrics endpoint is available"}, status=status.HTTP_200_OK)
    except Exception as e:
        logger.error(f"Error processing metrics data: {str(e)}", exc_info=True)
        return Response({"status": "error", "message": "Failed to process metrics data"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# @api_view(['GET', 'POST'])
# @permission_classes([AllowAny])
# @throttle_classes([MetricsRateThrottle])
# @renderer_classes([JSONRenderer])  # 👈 this disables HTML rendering and template lookup
# def metrics_view(request, version=None, *args, **kwargs):
#     """
#     Endpoint for receiving frontend performance metrics.
#     """
#     try:
#         if request.method == 'POST':
#             # Try to parse JSON data
#             try:
#                 data = JSONParser().parse(request)
#             except:
#                 # If JSON parsing fails, try to parse as plain text
#                 try:
#                     data = json.loads(request.body.decode('utf-8'))
#                 except:
#                     return Response(
#                         {"status": "error", "message": "Invalid data format. Expected JSON."},
#                         status=status.HTTP_400_BAD_REQUEST
#                     )
#
#             logger.info(f"Received metrics data: {data}")
#             return Response({"status": "success", "message": "Metrics received"}, status=status.HTTP_200_OK)
#         else:  # GET request
#             return Response({"status": "success", "message": "Metrics endpoint is available"}, status=status.HTTP_200_OK)
#     except Exception as e:
#         logger.error(f"Error processing metrics data: {str(e)}")
#         return Response(
#             {"status": "error", "message": "Failed to process metrics data"},
#             status=status.HTTP_500_INTERNAL_SERVER_ERROR
#         )

@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
@throttle_classes([MetricsRateThrottle])
@renderer_classes([JSONRenderer])
def errors_view(request, version=None, *args, **kwargs):
    """
    Endpoint for receiving frontend error reports.

    This endpoint accepts error data from the frontend
    and logs it for analysis and debugging.
    """
    try:
        if request.method == 'POST':
            # Log the error data
            logger.error(f"Frontend error reported: {request.data}")

            # Process error data here (e.g., store in database, send to error tracking service)
            # For now, we'll just log it

            return Response({"status": "success", "message": "Error report received"}, status=status.HTTP_200_OK)
        else:  # GET request
            # Return a simple response for GET requests
            return Response({"status": "success", "message": "Errors endpoint is available"}, status=status.HTTP_200_OK)
    except Exception as e:
        logger.error(f"Error processing error report: {str(e)}")
        return Response(
            {"status": "error", "message": "Failed to process error report"}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
@throttle_classes([MetricsRateThrottle])
@renderer_classes([JSONRenderer])
def alerts_view(request, version=None, *args, **kwargs):
    """
    Endpoint for receiving frontend performance alerts.

    This endpoint accepts performance alert data from the frontend
    and logs it for analysis and monitoring.
    """
    try:
        if request.method == 'POST':
            # Log the alert data
            logger.warning(f"Frontend alert received: {request.data}")

            # Process alert data here (e.g., store in database, send to alerting service)
            # For now, we'll just log it

            return Response({"status": "success", "message": "Alert received"}, status=status.HTTP_200_OK)
        else:  # GET request
            # Return a simple response for GET requests
            return Response({"status": "success", "message": "Alerts endpoint is available"}, status=status.HTTP_200_OK)
    except Exception as e:
        logger.error(f"Error processing alert: {str(e)}")
        return Response(
            {"status": "error", "message": "Failed to process alert"}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
