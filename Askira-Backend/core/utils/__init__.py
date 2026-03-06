"""
Core utilities package.

This package provides various utility functions for the application.
"""

# Import common utilities for easier access
from .errors import api_response, custom_exception_handler
from .encryption import encrypt, decrypt

# Import caching utilities
from .cache import (
    cache_response,
    invalidate_cache,
    invalidate_cache_pattern,
    clear_user_cache,
    clear_model_cache,
)

# Import email utilities
from .email import send_email, send_email_async

# Import file handling utilities
from .file_handlers import (
    TempFileHandler,
    save_buffer_to_model_field,
    save_file_to_model_field,
)

# Import logging utilities
from .logging_utils import (
    get_request_id,
    log_exception,
    log_function_call,
)

# Import exception handling utilities
from .exceptions import (
    BaseAskiraException,
    ValidationError,
    AuthenticationError,
    AuthorizationError,
    ResourceError,
    ServiceError,
    to_api_exception,
)
