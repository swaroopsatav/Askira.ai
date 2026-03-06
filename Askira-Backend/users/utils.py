import logging
# Import the encryption service from core
from core.utils.encryption_service import encryption_service
from core.utils.cache import cache_response, invalidate_cache_pattern
# Import the custom exception handler from core.utils.errors
from core.utils.errors import custom_exception_handler, api_response as core_api_response
# Import email utilities from core
from core.utils.email import send_email, send_email_async


# Set up logging
logger = logging.getLogger(__name__)

# Re-export encrypt and decrypt functions from the encryption service
# This maintains backward compatibility with existing code
encrypt = encryption_service.encrypt
decrypt = encryption_service.decrypt

# Re-export caching utilities from core.utils.cache
# This provides a consistent interface for caching across the application
cached = cache_response
invalidate_cache = invalidate_cache_pattern
# Re-export email functions with legacy names for backward compatibility
send_custom_email = send_email
send_custom_email_async = send_email_async
# Re-export api_response for consistent error handling
# This ensures all API responses follow the same format
api_response = core_api_response
