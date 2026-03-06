from rest_framework.throttling import AnonRateThrottle, UserRateThrottle

class MetricsRateThrottle(AnonRateThrottle):
    """
    Throttle for metrics endpoints.
    
    This throttle is more permissive than the general anon throttle
    to allow for frequent metrics reporting from the frontend.
    """
    scope = 'metrics'
    rate = '1000/hour'  # Allow up to 1000 requests per hour